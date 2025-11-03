from __future__ import annotations

import csv
import io
import os
import shutil
import sys
from datetime import datetime, date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Form, Request, UploadFile, File, Depends, HTTPException, Query
from fastapi.responses import HTMLResponse, RedirectResponse, StreamingResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select, or_, func
from sqlalchemy.orm import Session, joinedload
from urllib.parse import quote
import re
try:
    import httpx  # type: ignore
except Exception:  # httpx optional; endpoint will guard
    httpx = None  # type: ignore

try:
    from .database import engine, SessionLocal, DATA_DIR  # type: ignore
    from .models import Base, Herb, Member, Patient, Prescription, PrescriptionItem, BackupRecord  # type: ignore
    from .utils import gen_pinyin, levenshtein, round_half_up_to_int, parse_synonyms  # type: ignore
except Exception:  # When running as script
    from app.database import engine, SessionLocal, DATA_DIR  # type: ignore
    from app.models import Base, Herb, Member, Patient, Prescription, PrescriptionItem, BackupRecord  # type: ignore
    from app.utils import gen_pinyin, levenshtein, round_half_up_to_int, parse_synonyms  # type: ignore


app = FastAPI(title="Herbal Pricing App", version="0.1.0")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Ensure folders
TEMPLATES_DIR = Path(os.environ.get("TEMPLATES_DIR", "templates"))
STATIC_DIR = Path(os.environ.get("STATIC_DIR", "static"))
if not getattr(sys, 'frozen', False):
    TEMPLATES_DIR.mkdir(exist_ok=True)
    STATIC_DIR.mkdir(exist_ok=True)


from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


# Create tables
Base.metadata.create_all(bind=engine)


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


# Auto seed herbs on first run
@app.on_event("startup")
def _auto_seed():
    from decimal import Decimal
    with SessionLocal() as db:
        cnt = db.execute(select(func.count()).select_from(Herb)).scalar_one()
        if cnt and int(cnt) > 0:
            return
        herbs_data = [
            ("黄芪", "2.5", "北芪;黄耆", "益气固表"),
            ("当归", "3.8", "秦归", "补血活血"),
            ("党参", "2.2", "上党参", "益气健脾"),
            ("白术", "1.8", "苍术(非)", "健脾燥湿"),
            ("茯苓", "1.5", "云苓", "利水渗湿"),
            ("甘草", "1.0", "炙甘草;国老", "调和诸药"),
            ("枸杞子", "2.0", "枸杞", "滋补肝肾"),
            ("山药", "1.6", "淮山", "补脾养胃"),
            ("陈皮", "1.2", "橘皮", "理气燥湿"),
            ("半夏", "2.9", "清半夏", "燥湿化痰"),
            ("川芎", "3.0", "", "活血行气"),
            ("白芍", "2.4", "芍药", "养血柔肝"),
            ("熟地黄", "3.5", "", "滋阴补血"),
            ("丹参", "2.7", "", "活血祛瘀"),
            ("黄连", "4.2", "川连", "清热燥湿"),
            ("黄柏", "3.9", "关黄柏", "清热燥湿"),
            ("连翘", "2.1", "", "清热解毒"),
            ("金银花", "2.6", "忍冬花", "清热解毒"),
            ("菊花", "1.3", "杭菊", "疏风清热"),
            ("牛蒡子", "1.4", "大力子", "宣肺利咽"),
        ]
        for name, price_str, syns, note in herbs_data:
            p_full, p_abbr = gen_pinyin(name)
            price = Decimal(price_str).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            db.add(
                Herb(
                    name_cn=name,
                    pinyin_full=p_full,
                    pinyin_abbr=p_abbr,
                    synonyms=syns,
                    unit_price_yuan_per_g=price,
                    note=note,
                )
            )
        db.commit()


@app.get("/", response_class=HTMLResponse)
def index(request: Request, db: Session = Depends(get_db)):
    today = datetime.now().strftime("%Y-%m-%d")
    total_today = db.execute(
        select(func.coalesce(func.sum(Prescription.total_yuan), 0)).where(
            Prescription.visit_date == today
        )
    ).scalar_one()
    count_today = db.execute(
        select(func.count()).where(Prescription.visit_date == today)
    ).scalar_one()
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "total_today": int(total_today or 0),
            "count_today": int(count_today or 0),
        },
    )


@app.get("/settings", response_class=HTMLResponse)
def settings_page(request: Request):
    return templates.TemplateResponse("settings.html", {"request": request})


# Herbs CRUD and search
@app.get("/herbs", response_class=HTMLResponse)
def herbs_list(request: Request, q: Optional[str] = None, db: Session = Depends(get_db)):
    query = select(Herb)
    if q:
        like = f"%{q.lower()}%"
        query = query.where(
            or_(
                func.lower(Herb.name_cn).like(like),
                func.lower(Herb.pinyin_full).like(like),
                func.lower(Herb.pinyin_abbr).like(like),
                func.lower(Herb.synonyms).like(like),
            )
        )
    herbs = db.execute(query.order_by(Herb.name_cn.asc())).scalars().all()
    return templates.TemplateResponse("herbs_list.html", {"request": request, "herbs": herbs, "q": q or ""})


@app.get("/herbs/new", response_class=HTMLResponse)
def herbs_new(request: Request):
    return templates.TemplateResponse("herbs_form.html", {"request": request, "herb": None})


@app.post("/herbs/new")
def herbs_create(
    name_cn: str = Form(...),
    unit_price_yuan_per_g: str = Form("0"),
    synonyms: Optional[str] = Form(None),
    category: Optional[str] = Form(None),
    note: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    p_full, p_abbr = gen_pinyin(name_cn)
    # quantize to 2 decimals
    try:
        price = Decimal(str(unit_price_yuan_per_g)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    except Exception:
        price = Decimal('0.00')
    herb = Herb(
        name_cn=name_cn.strip(),
        pinyin_full=p_full,
        pinyin_abbr=p_abbr,
        synonyms=(synonyms or ""),
        unit_price_yuan_per_g=price,
        category=category,
        note=note,
    )
    db.add(herb)
    db.commit()
    return RedirectResponse(url="/herbs", status_code=303)


@app.get("/herbs/{herb_id}/edit", response_class=HTMLResponse)
def herbs_edit(herb_id: int, request: Request, db: Session = Depends(get_db)):
    herb = db.get(Herb, herb_id)
    if not herb:
        raise HTTPException(status_code=404, detail="Herb not found")
    return templates.TemplateResponse("herbs_form.html", {"request": request, "herb": herb})


@app.post("/herbs/{herb_id}/edit")
def herbs_update(
    herb_id: int,
    name_cn: str = Form(...),
    unit_price_yuan_per_g: str = Form("0"),
    synonyms: Optional[str] = Form(None),
    category: Optional[str] = Form(None),
    note: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    herb = db.get(Herb, herb_id)
    if not herb:
        raise HTTPException(status_code=404, detail="Herb not found")
    herb.name_cn = name_cn.strip()
    p_full, p_abbr = gen_pinyin(herb.name_cn)
    herb.pinyin_full = p_full
    herb.pinyin_abbr = p_abbr
    if synonyms is not None:
        herb.synonyms = synonyms
    try:
        herb.unit_price_yuan_per_g = Decimal(str(unit_price_yuan_per_g)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    except Exception:
        pass
    if category is not None:
        herb.category = category
    if note is not None:
        herb.note = note
    db.commit()
    return RedirectResponse(url="/herbs", status_code=303)


@app.post("/herbs/{herb_id}/delete")
def herbs_delete(herb_id: int, db: Session = Depends(get_db)):
    herb = db.get(Herb, herb_id)
    if herb:
        # 先将所有引用本药材的处方明细解除关联，保留名称与价格等快照
        from sqlalchemy import update
        db.execute(update(PrescriptionItem).where(PrescriptionItem.herb_id==herb_id).values(herb_id=None))
        db.flush()
        db.delete(herb)
        db.commit()
    return RedirectResponse(url="/herbs", status_code=303)


@app.get("/api/herbs")
def herbs_search(q: Optional[str] = None, limit: int = 20, db: Session = Depends(get_db)):
    q = (q or "").strip()
    query = select(Herb)
    if q:
        like = f"%{q.lower()}%"
        query = query.where(
            or_(
                func.lower(Herb.name_cn).like(like),
                func.lower(Herb.pinyin_full).like(like),
                func.lower(Herb.pinyin_abbr).like(like),
                func.lower(Herb.synonyms).like(like),
            )
        )
    herbs = db.execute(query.limit(limit)).scalars().all()
    # Basic ranking by distance on abbr if ascii letters only
    if q and q.isascii():
        herbs.sort(key=lambda h: levenshtein(q.lower(), (h.pinyin_abbr or "").lower()))
    return {
        "items": [
            {
                "id": h.id,
                "name_cn": h.name_cn,
                "unit_price_yuan_per_g": float(h.unit_price_yuan_per_g or 0),
                "pinyin_abbr": h.pinyin_abbr,
            }
            for h in herbs
        ]
    }


@app.get("/api/patients")
def patients_search(q: Optional[str] = None, limit: int = 20, db: Session = Depends(get_db)):
    q = (q or "").strip()
    query = select(Patient)
    if q:
        like = f"%{q}%"
        query = query.where(or_(Patient.name.like(like), Patient.phone.like(like)))
    pts = db.execute(query.limit(limit)).scalars().all()
    return {
        "items": [
            {
                "id": p.id,
                "name": p.name,
                "phone": p.phone,
                "member_discount": p.member.discount_rate if p.member and p.member.discount_rate is not None else None,
            }
            for p in pts
        ]
    }


@app.get("/herbs/export")
def herbs_export(db: Session = Depends(get_db)):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["name_cn", "unit_price_yuan_per_g", "synonyms", "category", "note", "pinyin_full", "pinyin_abbr"])
    for h in db.execute(select(Herb).order_by(Herb.name_cn)).scalars().all():
        writer.writerow([
            h.name_cn,
            f"{(h.unit_price_yuan_per_g or 0):.1f}",
            h.synonyms or "",
            h.category or "",
            h.note or "",
            h.pinyin_full or "",
            h.pinyin_abbr or "",
        ])
    output.seek(0)
    headers = {"Content-Disposition": f"attachment; filename=herbs_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"}
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv", headers=headers)


@app.post("/herbs/import")
async def herbs_import(request: Request, file: UploadFile = File(...), db: Session = Depends(get_db)):
    content = await file.read()
    # 兼容常见编码（UTF-8/UTF-16/GBK）
    text: str
    try:
        # BOM 优先
        if content.startswith(b"\xff\xfe") or content.startswith(b"\xfe\xff"):
            text = content.decode("utf-16")
        else:
            text = content.decode("utf-8-sig")
    except Exception:
        try:
            text = content.decode("gbk")
        except Exception:
            text = content.decode("utf-8", errors="ignore")

    # 自动探测分隔符（逗号/制表符/分号）
    sample = text[:4096]
    delimiter = ","
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        delimiter = dialect.delimiter
    except Exception:
        if sample.count("\t") > sample.count(","):
            delimiter = "\t"
        elif sample.count(";") > sample.count(","):
            delimiter = ";"

    sio = io.StringIO(text)
    reader = csv.DictReader(sio, delimiter=delimiter)

    # 字段名映射，容错常见中英文标题
    def norm(s: str | None) -> str:
        return (s or "").strip()

    raw_headers = [h or "" for h in (reader.fieldnames or [])]
    def hn(z: str) -> str:
        return (z or "").replace("\ufeff", "").strip().lower().replace(" ", "")
    headers_norm = [hn(h) for h in raw_headers]
    def choose(cands: list[str]) -> str | None:
        for i, h in enumerate(headers_norm):
            if h in cands:
                return raw_headers[i]
        return None

    name_col = choose(["name_cn", "name", "名称", "品名", "药名"]) or (raw_headers[0] if raw_headers else None)
    price_col = choose(["unit_price_yuan_per_g", "价格", "單價", "单价", "price", "unitprice"]) or None
    syn_col = choose(["synonyms", "同义词", "同義詞"]) or None
    cat_col = choose(["category", "分类", "分類"]) or None
    note_col = choose(["note", "备注", "備註"]) or None
    # 拼音字段，兼容拼写 pinyin_fu
    p_full_col = choose(["pinyin_full", "pinyin", "拼音", "拼音全拼", "pinyinfu", "pinyin_fu"]) or None
    p_abbr_col = choose(["pinyin_abbr", "abbr", "pyabbr", "首字母", "简拼", "jianpin"]) or None

    created = 0
    updated = 0
    total = 0
    skipped_blank = 0
    duplicates_in_file = 0
    errors: list[str] = []
    warnings: list[str] = []
    seen_names: set[str] = set()

    row_idx = 0
    for row in reader:
        row_idx += 1
        try:
            name = norm(row.get(name_col))
            if not name:
                skipped_blank += 1
                continue
            if name in seen_names:
                duplicates_in_file += 1
            else:
                seen_names.add(name)
            total += 1
            herb = db.execute(select(Herb).where(Herb.name_cn == name)).scalar_one_or_none()
            p_full = norm(row.get(p_full_col))
            p_abbr = norm(row.get(p_abbr_col))
            if not p_full or not p_abbr:
                p_full, p_abbr = gen_pinyin(name)
            if herb is None:
                herb = Herb(name_cn=name)
                db.add(herb)
                created += 1
            else:
                updated += 1
            # 价格
            try:
                price_val = row.get(price_col)
                herb.unit_price_yuan_per_g = Decimal(str(price_val or 0)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            except Exception as ex:
                herb.unit_price_yuan_per_g = Decimal('0.00')
                if len(warnings) < 10:
                    warnings.append(f"第{row_idx}行：价格解析失败，已置0。原值={row.get(price_col)!r}")
            # 其他字段
            herb.synonyms = norm(row.get(syn_col))
            herb.category = norm(row.get(cat_col))
            herb.note = norm(row.get(note_col))
            herb.pinyin_full = p_full
            herb.pinyin_abbr = p_abbr
        except Exception as ex:
            if len(errors) < 10:
                errors.append(f"第{row_idx}行导入失败：{ex}")
            continue

    db.commit()

    # AJAX 提交时返回 JSON，普通表单则重定向
    want_json = "xmlhttprequest" in (request.headers.get("X-Requested-With", "")).lower() or \
                "application/json" in (request.headers.get("Accept", "").lower())
    if want_json:
        return JSONResponse({
            "ok": True,
            "created": created,
            "updated": updated,
            "total": total,
            "skipped_blank": skipped_blank,
            "duplicates_in_file": duplicates_in_file,
            "warnings": warnings,
            "errors": errors,
        })
    return RedirectResponse(url="/herbs", status_code=303)


# Members CRUD
@app.get("/members", response_class=HTMLResponse)
def members_list(request: Request, db: Session = Depends(get_db)):
    members = db.execute(select(Member).order_by(Member.name)).scalars().all()
    return templates.TemplateResponse("members_list.html", {"request": request, "members": members})


@app.get("/members/new", response_class=HTMLResponse)
def members_new(request: Request):
    return templates.TemplateResponse("members_form.html", {"request": request, "member": None})


@app.post("/members/new")
def members_create(
    name: str = Form(...),
    phone: Optional[str] = Form(None),
    gender: Optional[str] = Form(None),
    birthdate: Optional[str] = Form(None),
    discount_rate: Optional[int] = Form(None),
    db: Session = Depends(get_db),
):
    mem = Member(
        name=name.strip(),
        phone=phone or None,
        gender=gender or None,
        birthdate=birthdate or None,
        discount_rate=int(discount_rate) if discount_rate not in (None, "") else None,
    )
    db.add(mem)
    db.commit()
    return RedirectResponse(url="/members", status_code=303)


@app.get("/members/{member_id}/edit", response_class=HTMLResponse)
def members_edit(member_id: int, request: Request, db: Session = Depends(get_db)):
    mem = db.get(Member, member_id)
    if not mem:
        raise HTTPException(404, "Member not found")
    return templates.TemplateResponse("members_form.html", {"request": request, "member": mem})


@app.post("/members/{member_id}/edit")
def members_update(
    member_id: int,
    name: str = Form(...),
    phone: Optional[str] = Form(None),
    gender: Optional[str] = Form(None),
    birthdate: Optional[str] = Form(None),
    discount_rate: Optional[int] = Form(None),
    db: Session = Depends(get_db),
):
    mem = db.get(Member, member_id)
    if not mem:
        raise HTTPException(404, "Member not found")
    mem.name = name.strip()
    mem.phone = phone or None
    mem.gender = gender or None
    mem.birthdate = birthdate or None
    mem.discount_rate = int(discount_rate) if discount_rate not in (None, "") else None
    db.commit()
    return RedirectResponse(url="/members", status_code=303)


@app.post("/members/{member_id}/delete")
def members_delete(member_id: int, db: Session = Depends(get_db)):
    mem = db.get(Member, member_id)
    if mem:
        db.delete(mem)
        db.commit()
    return RedirectResponse(url="/members", status_code=303)


# Patients CRUD (simple)
@app.get("/patients", response_class=HTMLResponse)
def patients_list(request: Request, db: Session = Depends(get_db)):
    pts = db.execute(select(Patient).order_by(Patient.created_at.desc())).scalars().all()
    members = db.execute(select(Member).order_by(Member.name)).scalars().all()
    return templates.TemplateResponse("patients_list.html", {"request": request, "patients": pts, "members": members})


@app.get("/settings/patients", response_class=HTMLResponse)
def settings_patients(
    request: Request,
    q: Optional[str] = None,
    selected_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    """患者设置页 - 优化查询性能"""
    # 查询患者列表（如果需要显示会员信息，可以 joinedload Member）
    query = select(Patient).options(joinedload(Patient.member))
    if q:
        like = f"%{q}%"
        query = query.where(or_(Patient.name.like(like), Patient.phone.like(like)))
    patients = db.execute(query.order_by(Patient.created_at.desc())).scalars().all()
    
    # 统计每个患者的处方数量
    counts_rows = db.execute(
        select(Prescription.patient_id, func.count()).group_by(Prescription.patient_id)
    ).all()
    visit_counts = {pid: cnt for pid, cnt in counts_rows}
    
    # 加载选中患者的详情和处方记录
    selected_patient = None
    visits = []
    if selected_id:
        selected_patient = db.get(Patient, int(selected_id))
        if selected_patient:
            # 预加载处方记录的患者信息（虽然是同一个患者，但保持一致性）
            visits_query = (
                select(Prescription)
                .options(joinedload(Prescription.patient))
                .where(Prescription.patient_id == selected_patient.id)
                .order_by(Prescription.visit_date.desc())
            )
            visits = db.execute(visits_query).scalars().all()
    
    return templates.TemplateResponse(
        "settings_patients.html",
        {
            "request": request,
            "patients": patients,
            "visit_counts": visit_counts,
            "selected_id": int(selected_id) if selected_id else None,
            "selected_patient": selected_patient,
            "visits": visits,
            "q": q or "",
        },
    )


@app.get("/patients/new", response_class=HTMLResponse)
def patients_new(request: Request, db: Session = Depends(get_db)):
    members = db.execute(select(Member).order_by(Member.name)).scalars().all()
    return templates.TemplateResponse("patients_form.html", {"request": request, "patient": None, "members": members})


@app.post("/patients/new")
def patients_create(
    name: str = Form(...),
    age: Optional[int] = Form(None),
    gender: Optional[str] = Form(None),
    phone: Optional[str] = Form(None),
    member_id: Optional[int] = Form(None),
    db: Session = Depends(get_db),
):
    pt = Patient(
        name=name.strip(),
        age=int(age) if age not in (None, "") else None,
        gender=gender or None,
        phone=phone or None,
        member_id=int(member_id) if member_id not in (None, "") else None,
    )
    db.add(pt)
    db.commit()
    return RedirectResponse(url="/patients", status_code=303)


@app.get("/patients/{patient_id}/edit", response_class=HTMLResponse)
def patients_edit(patient_id: int, request: Request, db: Session = Depends(get_db)):
    pt = db.get(Patient, patient_id)
    if not pt:
        raise HTTPException(404, "Patient not found")
    members = db.execute(select(Member).order_by(Member.name)).scalars().all()
    return templates.TemplateResponse("patients_form.html", {"request": request, "patient": pt, "members": members})


@app.post("/patients/{patient_id}/edit")
def patients_update(
    patient_id: int,
    name: str = Form(...),
    age: Optional[int] = Form(None),
    gender: Optional[str] = Form(None),
    phone: Optional[str] = Form(None),
    member_id: Optional[int] = Form(None),
    db: Session = Depends(get_db),
):
    pt = db.get(Patient, patient_id)
    if not pt:
        raise HTTPException(404, "Patient not found")
    pt.name = name.strip()
    pt.age = int(age) if age not in (None, "") else None
    pt.gender = gender or None
    pt.phone = phone or None
    pt.member_id = int(member_id) if member_id not in (None, "") else None
    db.commit()
    return RedirectResponse(url="/patients", status_code=303)


@app.post("/patients/{patient_id}/delete")
def patients_delete(patient_id: int, db: Session = Depends(get_db)):
    pt = db.get(Patient, patient_id)
    if pt:
        db.delete(pt)
        db.commit()
    return RedirectResponse(url="/patients", status_code=303)


# Prescriptions
def compute_prescription_totals(
    items: list[dict], doses: int, decoction_fee_per_dose: int, discount_rate: Optional[int]
) -> tuple[Decimal, int]:
    # items: [{grams:int, unit_price:Decimal}]
    line_sum = Decimal('0')
    for it in items:
        grams = Decimal(str(int(it.get("grams", 0) or 0)))
        unit_price = Decimal(str(it.get("unit_price_yuan_per_g", 0) or 0))
        line_sum += grams * unit_price
    subtotal = line_sum * Decimal(str(max(doses, 1)))
    if discount_rate is not None:
        subtotal = (subtotal * (Decimal(discount_rate) / Decimal('100')))
    # total before rounding int
    decoction_total = Decimal(str(max(doses, 1) * int(decoction_fee_per_dose or 0)))
    total_decimal = subtotal + decoction_total
    total_int = round_half_up_to_int(total_decimal)
    # keep subtotal two decimals for record
    return subtotal.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP), int(total_int)


@app.get("/prescriptions/new", response_class=HTMLResponse)
def prescription_new(request: Request, db: Session = Depends(get_db)):
    herbs = db.execute(select(Herb).order_by(Herb.name_cn)).scalars().all()
    patients = db.execute(select(Patient).order_by(Patient.created_at.desc())).scalars().all()
    members = db.execute(select(Member).order_by(Member.name)).scalars().all()
    today = datetime.now().strftime("%Y-%m-%d")
    return templates.TemplateResponse(
        "prescription_new.html",
        {"request": request, "herbs": herbs, "patients": patients, "members": members, "today": today},
    )


@app.post("/prescriptions")
async def prescription_create(
    request: Request,
    patient_id: Optional[int] = Form(None),
    patient_name: Optional[str] = Form(None),
    patient_age: Optional[int] = Form(None),
    patient_gender: Optional[str] = Form(None),
    patient_phone: Optional[str] = Form(None),
    member_id: Optional[int] = Form(None),
    visit_date: str = Form(...),
    diagnosis: Optional[str] = Form(None),
    doses: int = Form(7),
    decoction_fee_per_dose_yuan: int = Form(2),
    is_member: Optional[bool] = Form(False),
    member_discount_rate: Optional[int] = Form(None),
    db: Session = Depends(get_db),
):
    form = await request.form()
    # Collect items arrays
    herb_ids = form.getlist("item_herb_id")
    grams_list = form.getlist("item_grams")
    unit_prices = form.getlist("item_unit_price")
    names = form.getlist("item_name")
    items_data = []
    for i in range(len(herb_ids)):
        try:
            hid = int(herb_ids[i]) if herb_ids[i] else None
            grams = int(grams_list[i] or 0)
            unit_price = Decimal(str(unit_prices[i] or 0)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            name = names[i] or ""
        except Exception:
            continue
        if grams <= 0 or not name:
            continue
        items_data.append({
            "herb_id": hid,
            "grams": grams,
            "unit_price_yuan_per_g": unit_price,
            "name": name,
        })
    if not items_data:
        raise HTTPException(400, "处方明细为空")

    # Prepare patient
    patient = None
    if patient_id:
        patient = db.get(Patient, int(patient_id))
    else:
        if not patient_name:
            raise HTTPException(400, "缺少患者姓名")
        patient = Patient(
            name=patient_name.strip(),
            age=int(patient_age) if patient_age not in (None, "") else None,
            gender=patient_gender or None,
            phone=patient_phone or None,
            member_id=int(member_id) if member_id not in (None, "") else None,
        )
        db.add(patient)
        db.flush()

    # Determine discount
    discount_rate_val: Optional[int] = None
    if is_member and (member_discount_rate not in (None, "")):
        discount_rate_val = int(member_discount_rate)
    elif patient and patient.member_id:
        mem = db.get(Member, patient.member_id)
        if mem and mem.discount_rate is not None:
            discount_rate_val = int(mem.discount_rate)

    subtotal, total = compute_prescription_totals(
        items=[{"grams": it["grams"], "unit_price_yuan_per_g": it["unit_price_yuan_per_g"]} for it in items_data],
        doses=int(doses or 1),
        decoction_fee_per_dose=int(decoction_fee_per_dose_yuan or 0),
        discount_rate=discount_rate_val,
    )

    pres = Prescription(
        patient_id=patient.id,
        visit_date=visit_date,
        diagnosis=diagnosis or None,
        doses=int(doses or 1),
        decoction_fee_per_dose_yuan=int(decoction_fee_per_dose_yuan or 0),
        is_member=bool(is_member),
        member_discount_rate=discount_rate_val,
        subtotal_yuan=subtotal,
        total_yuan=total,
    )
    db.add(pres)
    db.flush()
    for it in items_data:
        db.add(
            PrescriptionItem(
                prescription_id=pres.id,
                # 存独立快照，不再引用药材表，避免被删除影响历史处方
                herb_id=None,
                herb_name_snapshot=it["name"],
                grams=it["grams"],
                unit_price_yuan_per_g=it["unit_price_yuan_per_g"],
                line_total_yuan=Decimal(str(it["grams"])) * Decimal(str(it["unit_price_yuan_per_g"])),
            )
        )
    db.commit()
    return RedirectResponse(url=f"/prescriptions/{pres.id}", status_code=303)


@app.get("/prescriptions/{prescription_id}", response_class=HTMLResponse)
def prescription_show(prescription_id: int, request: Request, db: Session = Depends(get_db)):
    """处方详情页 - 使用 joinedload 预加载关联数据"""
    query = (
        select(Prescription)
        .options(
            joinedload(Prescription.patient),
            joinedload(Prescription.items).joinedload(PrescriptionItem.herb)
        )
        .where(Prescription.id == prescription_id)
    )
    pres = db.execute(query).scalar_one_or_none()
    if not pres:
        raise HTTPException(404, "Prescription not found")
    return templates.TemplateResponse("prescription_show.html", {"request": request, "pres": pres})


# Stats
@app.get("/stats", response_class=HTMLResponse)
def stats_page(
    request: Request,
    period: str = Query(default="month"),
    year: str = Query(default=""),
    month: str = Query(default=""),
    member_id: str = Query(default=""),
    db: Session = Depends(get_db),
):
    """
    统计页面 - 重构版本
    
    修复问题：
    1. 所有参数统一使用字符串类型，避免 FastAPI 类型验证失败
    2. 使用 joinedload 预加载关联数据，解决 N+1 查询问题
    3. 改进错误处理和默认值逻辑
    """
    now = datetime.now()
    
    # 解析并验证年份参数
    year_int: int
    if year and year.strip():
        try:
            year_int = int(year.strip())
            # 验证年份合理性
            if year_int < 1900 or year_int > 9999:
                year_int = now.year
        except ValueError:
            year_int = now.year
    else:
        year_int = now.year
    
    # 解析并验证月份参数
    month_int: Optional[int] = None
    if month and month.strip():
        try:
            m = int(month.strip())
            # 验证月份范围
            if 1 <= m <= 12:
                month_int = m
        except ValueError:
            pass
    
    # 解析会员ID参数
    member_id_int: Optional[int] = None
    if member_id and member_id.strip():
        try:
            member_id_int = int(member_id.strip())
        except ValueError:
            pass
    
    # 构建查询 - 使用 joinedload 预加载 patient 关系，避免 N+1 查询
    query = select(Prescription).options(joinedload(Prescription.patient))
    
    # 根据周期类型筛选日期
    if period == "month":
        if month_int:
            # 按月查询
            date_prefix = f"{year_int:04d}-{month_int:02d}"
            query = query.where(Prescription.visit_date.like(f"{date_prefix}-%"))
        else:
            # 如果选择按月但未指定月份，使用当前月
            date_prefix = f"{year_int:04d}-{now.month:02d}"
            query = query.where(Prescription.visit_date.like(f"{date_prefix}-%"))
            month_int = now.month
    elif period == "year":
        # 按年查询
        date_prefix = f"{year_int:04d}"
        query = query.where(Prescription.visit_date.like(f"{date_prefix}-%"))
    
    # 根据会员筛选
    if member_id_int:
        query = query.join(Patient).where(Patient.member_id == member_id_int)
    
    # 按日期降序排列
    query = query.order_by(Prescription.visit_date.desc(), Prescription.id.desc())
    
    # 执行查询
    prescriptions = db.execute(query).scalars().all()
    
    # 计算统计数据
    total_amount = sum(p.total_yuan for p in prescriptions)
    prescription_count = len(prescriptions)
    
    # 获取所有会员列表
    members = db.execute(select(Member).order_by(Member.name)).scalars().all()
    
    # 准备模板数据
    template_data = {
        "request": request,
        "period": period,
        "year": year_int,
        "month": month_int,
        "member_id": member_id_int,
        "prescriptions": prescriptions,
        "count": prescription_count,
        "total": total_amount,
        "members": members,
    }
    
    return templates.TemplateResponse("stats.html", template_data)


# Backup
@app.get("/backup", response_class=HTMLResponse)
def backup_page(request: Request, db: Session = Depends(get_db)):
    recs = db.execute(select(BackupRecord).order_by(BackupRecord.created_at.desc())).scalars().all()
    return templates.TemplateResponse("backup.html", {"request": request, "records": recs})


@app.post("/backup")
def backup_create(db: Session = Depends(get_db)):
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = DATA_DIR / "backups" / ts
    backup_dir.mkdir(parents=True, exist_ok=True)
    src = DATA_DIR / "clinic.db"
    dst = backup_dir / "clinic.db"
    shutil.copy2(src, dst)
    rec = BackupRecord(file_path=str(dst))
    db.add(rec)
    db.commit()
    return RedirectResponse(url="/backup", status_code=303)


# Seed demo data: 20 herbs and 5 prescriptions
@app.get("/admin/seed", response_class=HTMLResponse)
def admin_seed(db: Session = Depends(get_db)):
    # 20 common herbs (name, price, synonyms, note)
    herbs_data = [
        ("黄芪", "2.5", "北芪;黄耆", "益气固表"),
        ("当归", "3.8", "秦归", "补血活血"),
        ("党参", "2.2", "上党参", "益气健脾"),
        ("白术", "1.8", "苍术(非)", "健脾燥湿"),
        ("茯苓", "1.5", "云苓", "利水渗湿"),
        ("甘草", "1.0", "炙甘草;国老", "调和诸药"),
        ("枸杞子", "2.0", "枸杞", "滋补肝肾"),
        ("山药", "1.6", "淮山", "补脾养胃"),
        ("陈皮", "1.2", "橘皮", "理气燥湿"),
        ("半夏", "2.9", "清半夏", "燥湿化痰"),
        ("川芎", "3.0", "", "活血行气"),
        ("白芍", "2.4", "芍药", "养血柔肝"),
        ("熟地黄", "3.5", "", "滋阴补血"),
        ("丹参", "2.7", "", "活血祛瘀"),
        ("黄连", "4.2", "川连", "清热燥湿"),
        ("黄柏", "3.9", "关黄柏", "清热燥湿"),
        ("连翘", "2.1", "", "清热解毒"),
        ("金银花", "2.6", "忍冬花", "清热解毒"),
        ("菊花", "1.3", "杭菊", "疏风清热"),
        ("牛蒡子", "1.4", "大力子", "宣肺利咽"),
    ]
    created = 0
    for name, price_str, syns, note in herbs_data:
        herb = db.execute(select(Herb).where(Herb.name_cn == name)).scalar_one_or_none()
        p_full, p_abbr = gen_pinyin(name)
        price = Decimal(price_str).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        if herb is None:
            herb = Herb(
                name_cn=name,
                pinyin_full=p_full,
                pinyin_abbr=p_abbr,
                synonyms=syns,
                unit_price_yuan_per_g=price,
                note=note,
            )
            db.add(herb)
            created += 1
        else:
            herb.unit_price_yuan_per_g = price
            herb.pinyin_full = p_full
            herb.pinyin_abbr = p_abbr
            if syns:
                herb.synonyms = syns
            if note:
                herb.note = note
    db.commit()

    # Create sample members and patients if not existing
    mem_a = db.execute(select(Member).where(Member.name == "会员A")).scalar_one_or_none()
    if not mem_a:
        mem_a = Member(name="会员A", discount_rate=90)
        db.add(mem_a)
        db.flush()
    mem_b = db.execute(select(Member).where(Member.name == "会员B")).scalar_one_or_none()
    if not mem_b:
        mem_b = Member(name="会员B", discount_rate=85)
        db.add(mem_b)
        db.flush()
    p1 = db.execute(select(Patient).where(Patient.name == "张三")).scalar_one_or_none()
    if not p1:
        p1 = Patient(name="张三", age=30, gender="男", member_id=mem_a.id)
        db.add(p1)
        db.flush()
    p2 = db.execute(select(Patient).where(Patient.name == "李四")).scalar_one_or_none()
    if not p2:
        p2 = Patient(name="李四", age=28, gender="女")
        db.add(p2)
        db.flush()
    p3 = db.execute(select(Patient).where(Patient.name == "王五")).scalar_one_or_none()
    if not p3:
        p3 = Patient(name="王五", age=40, gender="男", member_id=mem_b.id)
        db.add(p3)
        db.flush()

    # Helper to pick herbs
    all_herbs = db.execute(select(Herb).order_by(Herb.id)).scalars().all()
    def pick(names):
        m = {h.name_cn: h for h in all_herbs}
        return [m[n] for n in names if n in m]

    plans = [
        (p1, ["黄芪","当归","白术"], 7, 2, 90),
        (p2, ["陈皮","半夏","茯苓"], 7, 2, None),
        (p3, ["川芎","白芍","熟地黄"], 7, 2, 85),
        (p1, ["连翘","金银花","菊花"], 5, 2, 90),
        (p2, ["山药","枸杞子","丹参"], 10, 2, None),
    ]
    today = datetime.now().date()
    count_pres = 0
    for idx, (pt, herbs_names, doses, dec_fee, disc) in enumerate(plans):
        # Skip if an identical prescription already exists today for patient
        exists = db.execute(
            select(Prescription).where(Prescription.patient_id==pt.id, Prescription.visit_date==today.strftime("%Y-%m-%d"))
        ).first()
        if exists:
            continue
        items_data = []
        for h in pick(herbs_names):
            grams = 10
            items_data.append({
                "herb_id": h.id,
                "grams": grams,
                "unit_price_yuan_per_g": h.unit_price_yuan_per_g,
                "name": h.name_cn,
            })
        subtotal, total = compute_prescription_totals(
            items=[{"grams": it["grams"], "unit_price_yuan_per_g": it["unit_price_yuan_per_g"]} for it in items_data],
            doses=doses,
            decoction_fee_per_dose=dec_fee,
            discount_rate=disc,
        )
        pres = Prescription(
            patient_id=pt.id,
            visit_date=(today).strftime("%Y-%m-%d"),
            diagnosis=None,
            doses=doses,
            decoction_fee_per_dose_yuan=dec_fee,
            is_member=disc is not None,
            member_discount_rate=disc,
            subtotal_yuan=subtotal,
            total_yuan=total,
        )
        db.add(pres)
        db.flush()
        for it in items_data:
            db.add(
                PrescriptionItem(
                    prescription_id=pres.id,
                    herb_id=None,
                    herb_name_snapshot=it["name"],
                    grams=it["grams"],
                    unit_price_yuan_per_g=it["unit_price_yuan_per_g"],
                    line_total_yuan=Decimal(str(it["grams"])) * Decimal(str(it["unit_price_yuan_per_g"])),
                )
            )
        count_pres += 1
    db.commit()
    return HTMLResponse(f"<html><body><h3>已创建示例：药材 {len(herbs_data)} 条（新增或更新），处方新增 {count_pres} 条。</h3><p><a href='/'>&larr; 返回首页</a></p></body></html>")


@app.get("/herbs/suggest_note")
async def herbs_suggest_note(name: str):
    nm = (name or "").strip()
    if not nm:
        raise HTTPException(status_code=400, detail="name is required")

    if httpx is None:
        return JSONResponse({"ok": False, "reason": "httpx not installed"}, status_code=503)

    def _distill(txt: str) -> str:
        t = (txt or "").strip()
        for key in ["功能主治", "主治", "功效", "性味归经", "用途"]:
            m = re.search(key + r"[:：]\s*(.+)", t)
            if m:
                return m.group(0)[:500]
        return t[:600]

    def strip_html(html: str) -> str:
        s = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", " ", html, flags=re.I)
        s = re.sub(r"<[^>]+>", "\n", s)
        s = re.sub(r"\s+", " ", s)
        return s

    def find_func_section(text: str) -> str:
        keys = ["功能主治", "主治", "功效", "功能", "适应症"]
        end_keys = ["用法用量", "性味归经", "性味与归经", "注意事项", "禁忌", "参考资料", "扩展阅读", "外部链接", "来源"]
        for k in keys:
            i = text.find(k)
            if i != -1:
                j = len(text)
                for ek in end_keys:
                    p = text.find(ek, i+1)
                    if p != -1:
                        j = min(j, p)
                chunk = text[i:j]
                return chunk.strip()[:600]
        # fallback: first 300 chars
        return text.strip()[:300]

    def extract_section_by_headings(html: str) -> str:
        # 适配以 <h2>/<h3> 等分节的站点（如中医百科）
        heads = []
        for m in re.finditer(r"<(h[2-4])[^>]*>(.*?)</\1>", html, flags=re.I|re.S):
            title = re.sub(r"<[^>]+>", "", m.group(2)).strip()
            heads.append((m.start(), title))
        if not heads:
            return ""
        # 找到“功能主治/主治/功效”开头的标题
        idx = None
        for i,(pos,title) in enumerate(heads):
            t = title.replace(" ", "")
            if any(key in t for key in ["功能主治","主治","功效","功效主治"]):
                idx = i; break
        if idx is None:
            return ""
        start = heads[idx][0]
        end = heads[idx+1][0] if idx+1 < len(heads) else len(html)
        section_html = html[start:end]
        return strip_html(section_html)

    def score_snippet(target_name: str, s: str, source: str) -> int:
        if not s: return -1
        sc = 0
        t = s
        if target_name and target_name in t:
            sc += 3
        for k in ["功能主治","主治","功效","功能","适应症","用于","常用于","治疗"]:
            if k in t:
                sc += 1
        ln = len(t)
        if 30 <= ln <= 600:
            sc += 2
        # 来源权重：中医百科 > 百度百科 > 360百科
        source_boost = {"zhongyibaike.com": 4, "baike.baidu.com": 2, "baike.so.com": 1}.get(source, 0)
        sc += source_boost
        return sc

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0 Safari/537.36",
        "Accept-Language": "zh-CN,zh;q=0.9"
    }

    sug: list[dict] = []
    async with httpx.AsyncClient(timeout=8, headers=headers, follow_redirects=True) as client:
        # 0) Bing 搜索（直接取高相关结果摘要）
        try:
            q = f"{nm} 功能主治"
            r = await client.get("https://cn.bing.com/search", params={"q": q, "mkt": "zh-CN"})
            html = r.text if r.status_code == 200 else ""
            if html:
                # 0.1 直接答案区域（如要点列表）
                ans = ""
                m = re.search(r"<div[^>]+class=\"b_focusTextLarge\"[^>]*>([\s\S]*?)</div>", html)
                if m:
                    ans = strip_html(m.group(1))
                if not ans:
                    # 尝试列表型答案
                    m2 = re.search(r"<div[^>]+class=\"b_vList\"[\s\S]*?</div>", html)
                    if m2:
                        lis = re.findall(r"<li[^>]*>([\s\S]*?)</li>", m2.group(0))
                        if lis:
                            ans = "；".join(strip_html(x) for x in lis)
                if ans:
                    sug.append({
                        "source": "bing.com",
                        "title": f"{nm} 功能主治（Bing 摘要）",
                        "url": str(r.request.url),
                        "text": ans[:600]
                    })

                # 0.2 普通搜索结果前几条
                blocks = re.findall(r"<li class=\"b_algo\"[\s\S]*?</li>", html)
                for blk in blocks[:3]:
                    urlm = re.search(r"<h2>\s*<a[^>]+href=\"([^\"]+)\"", blk)
                    sm = re.search(r"<div class=\"b_caption\">[\s\S]*?<p>([\s\S]*?)</p>", blk)
                    if not sm:
                        sm = re.search(r"<p>([\s\S]*?)</p>", blk)
                    link = urlm.group(1) if urlm else str(r.request.url)
                    snippet = strip_html(sm.group(1)) if sm else ""
                    if any(k in snippet for k in ["功能主治","主治","功效","用于","治疗","适应症"]) and len(snippet) >= 15:
                        sug.append({
                            "source": "bing.com",
                            "title": f"搜索结果：{nm}",
                            "url": link,
                            "text": snippet[:600]
                        })
        except Exception:
            pass

        # 1) 中医百科（更贴近中药材）
        # 1) 中医百科（更贴近中药材）
        try:
            url = f"https://zhongyibaike.com/wiki/{quote(nm)}"
            r = await client.get(url)
            html = r.text if r.status_code == 200 else ""
            if not html or ("没有与页面标题相同的页面" in html or "搜索结果" in html):
                # MediaWiki 搜索回退
                sresp = await client.get("https://zhongyibaike.com/index.php", params={"search": nm})
                sh = sresp.text
                m = re.search(r'/wiki/[^\"]+', sh)
                if m:
                    r = await client.get("https://zhongyibaike.com" + m.group(0))
                    html = r.text
            if html:
                text = extract_section_by_headings(html) or find_func_section(strip_html(html))
                if text:
                    sug.append({
                        "source": "zhongyibaike.com",
                        "title": nm,
                        "url": str(r.request.url),
                        "text": text.strip()
                    })
        except Exception:
            pass

        # 2) Baidu Baike
        try:
            # direct item
            url = f"https://baike.baidu.com/item/{quote(nm)}"
            r = await client.get(url)
            html = r.text if r.status_code == 200 else ""
            if not html or ("HTTP Status 404" in html):
                # fallback search
                sresp = await client.get("https://baike.baidu.com/search/word", params={"word": nm})
                html = sresp.text
                m = re.search(r"href=\"(/item/[^\"#]+)\"", html)
                if m:
                    r = await client.get("https://baike.baidu.com" + m.group(1))
                    html = r.text
            if html:
                text = strip_html(html)
                snippet = find_func_section(text)
                if snippet:
                    sug.append({
                        "source": "baike.baidu.com",
                        "title": nm,
                        "url": str(r.request.url),
                        "text": _distill(snippet)
                    })
        except Exception:
            pass

        # 3) 360 Baike
        try:
            sresp = await client.get("https://baike.so.com/search/", params={"q": nm})
            sh = sresp.text
            m = re.search(r"https?://baike\.so\.com/doc/[^\"'>]+", sh)
            target = m.group(0) if m else None
            if target:
                r = await client.get(target)
                html = r.text if r.status_code == 200 else ""
                if html:
                    text = strip_html(html)
                    snippet = find_func_section(text)
                    if snippet:
                        sug.append({
                            "source": "baike.so.com",
                            "title": nm,
                            "url": target,
                            "text": _distill(snippet)
                        })
        except Exception:
            pass

    # 质量筛选与排序
    sug_sorted = sorted(sug, key=lambda x: score_snippet(nm, x.get("text",""), x.get("source","")), reverse=True)
    # 仅返回最相关的前 2 条
    top = sug_sorted[:2]
    return JSONResponse({"ok": True, "name": nm, "suggestions": top})


def create_app():
    return app


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
