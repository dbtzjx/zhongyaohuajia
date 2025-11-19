from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


def now_ts() -> datetime:
    return datetime.utcnow()


class Herb(Base):
    __tablename__ = "herbs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name_cn: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    pinyin_full: Mapped[Optional[str]] = mapped_column(String(200), index=True)
    pinyin_abbr: Mapped[Optional[str]] = mapped_column(String(100), index=True)
    synonyms: Mapped[Optional[str]] = mapped_column(Text)  # semicolon separated
    unit_price_yuan_per_g: Mapped[float] = mapped_column(Numeric(10, 2), default=0.0)
    category: Mapped[Optional[str]] = mapped_column(String(100))
    note: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now_ts)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now_ts, onupdate=now_ts)

    items: Mapped[List['PrescriptionItem']] = relationship(
        back_populates="herb"
    )


class Member(Base):
    __tablename__ = "members"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), index=True)
    phone: Mapped[Optional[str]] = mapped_column(String(50), index=True)
    gender: Mapped[Optional[str]] = mapped_column(String(10))
    birthdate: Mapped[Optional[str]] = mapped_column(String(20))  # YYYY-MM-DD
    discount_rate: Mapped[Optional[int]] = mapped_column(Integer)  # 0-100
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now_ts)

    patients: Mapped[List['Patient']] = relationship(back_populates="member")


class Patient(Base):
    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), index=True)
    age: Mapped[Optional[int]] = mapped_column(Integer)
    gender: Mapped[Optional[str]] = mapped_column(String(10))
    phone: Mapped[Optional[str]] = mapped_column(String(50))
    member_id: Mapped[Optional[int]] = mapped_column(ForeignKey("members.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now_ts)

    member: Mapped[Optional['Member']] = relationship(back_populates="patients")
    prescriptions: Mapped[List['Prescription']] = relationship(
        back_populates="patient", cascade="all, delete-orphan"
    )


class Prescription(Base):
    __tablename__ = "prescriptions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id"))
    visit_date: Mapped[str] = mapped_column(String(20), index=True)  # YYYY-MM-DD
    diagnosis: Mapped[Optional[str]] = mapped_column(Text)
    doses: Mapped[int] = mapped_column(Integer, default=7)  # 付数/贴数
    decoction_fee_per_dose_yuan: Mapped[int] = mapped_column(Integer, default=2)
    is_member: Mapped[bool] = mapped_column(Boolean, default=False)
    member_discount_rate: Mapped[Optional[int]] = mapped_column(Integer)  # 0-100
    subtotal_yuan: Mapped[float] = mapped_column(Numeric(12, 2), default=0.0)
    total_yuan: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now_ts)

    patient: Mapped['Patient'] = relationship(back_populates="prescriptions")
    items: Mapped[List['PrescriptionItem']] = relationship(
        back_populates="prescription", cascade="all, delete-orphan"
    )


class PrescriptionItem(Base):
    __tablename__ = "prescription_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    prescription_id: Mapped[int] = mapped_column(ForeignKey("prescriptions.id"), index=True)
    herb_id: Mapped[Optional[int]] = mapped_column(ForeignKey("herbs.id"))
    herb_name_snapshot: Mapped[str] = mapped_column(String(100))
    grams: Mapped[int] = mapped_column(Integer, default=10)
    unit_price_yuan_per_g: Mapped[float] = mapped_column(Numeric(10, 2), default=0.0)
    line_total_yuan: Mapped[float] = mapped_column(Numeric(12, 2), default=0.0)

    prescription: Mapped['Prescription'] = relationship(back_populates="items")
    herb: Mapped[Optional['Herb']] = relationship(back_populates="items")


class BackupRecord(Base):
    __tablename__ = "backups"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    file_path: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now_ts)
