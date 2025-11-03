from __future__ import annotations

import math
import re
from typing import Optional
from decimal import Decimal, ROUND_HALF_UP, getcontext

try:
    from pypinyin import lazy_pinyin, Style  # type: ignore
except Exception:  # library might not be present at runtime
    lazy_pinyin = None  # type: ignore
    Style = None  # type: ignore


def gen_pinyin(text: str) -> tuple[str, str]:
    """Generate pinyin full and abbr from Chinese text.

    If pypinyin is unavailable, returns ('', '').
    """
    if not text:
        return "", ""
    if lazy_pinyin is None:
        return "", ""
    try:
        full_list = lazy_pinyin(text)
        full = "".join(full_list)
        abbr_list = lazy_pinyin(text, style=Style.FIRST_LETTER)  # type: ignore
        abbr = "".join(abbr_list)
        return full.lower(), abbr.lower()
    except Exception:
        return "", ""


def levenshtein(a: str, b: str) -> int:
    """Simple Levenshtein distance for fuzzy search."""
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i]
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            curr.append(
                min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
            )
        prev = curr
    return prev[-1]


def round_half_up_to_int(value: float | Decimal) -> int:
    """四舍五入到元（整数），使用 Decimal 的 ROUND_HALF_UP。"""
    d = Decimal(str(value))
    return int(d.quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def parse_synonyms(raw: Optional[str]) -> list[str]:
    if not raw:
        return []
    # split by ; or , and strip
    parts = re.split(r"[;,]", raw)
    return [p.strip() for p in parts if p.strip()]
