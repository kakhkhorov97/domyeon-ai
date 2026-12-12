"""Read sizes the way Korean interior and construction people write them, and show areas in ㎡ and 평.

Inside the program every length is a whole number of millimetres. As on Korean drawings, a plain
number means millimetres ("3600", "10,000"). Other units can be written: "4.5m", "4.5미터", "350cm".
"""

import re

MM_PER_UNIT = {
    "mm": 1, "밀리": 1, "밀리미터": 1,
    "cm": 10, "센티": 10, "센티미터": 10,
    "m": 1000, "미터": 1000,
}
SQUARE_METRES_PER_PYEONG = 400 / 121  # 1평 ≈ 3.3058㎡

# A plain number below this is almost certainly metres typed without a unit ("10" for 10 m).
SMALLEST_PLAIN_MM = 100

_UNITS = "|".join(sorted(MM_PER_UNIT, key=len, reverse=True))
_LENGTH = re.compile(rf"^\s*(\d[\d,]*(?:\.\d+)?)\s*({_UNITS})?\s*$", re.IGNORECASE)


def parse_length(value: object) -> int:
    """Read a length such as 3600, "10,000", "4.5m", "4.5미터" or "350cm" and return millimetres."""
    if isinstance(value, bool):
        raise ValueError(f"{value}은(는) 길이가 아닙니다")
    if isinstance(value, (int, float)):
        if value < 0:
            raise ValueError(f"길이는 0보다 작을 수 없습니다: {value}")
        number, unit = float(value), None
    elif isinstance(value, str) and (match := _LENGTH.match(value)):
        number, unit = float(match.group(1).replace(",", "")), match.group(2)
    else:
        raise ValueError(f"'{value}'은(는) 길이가 아닙니다. 3600 또는 3.6m처럼 적어 주세요")

    if unit is None and 0 < number < SMALLEST_PLAIN_MM:
        raise ValueError(
            f"숫자만 쓰면 mm로 읽습니다. {number:g}mm는 너무 작습니다. "
            f"{number:g}미터라면 '{number:g}m'로 적어 주세요"
        )
    return round(number * MM_PER_UNIT[(unit or "mm").lower()])


def format_mm(mm: int) -> str:
    """10000 -> '10,000' (millimetres, as dimensions are written on drawings)"""
    return f"{mm:,}"


def format_area(mm2: int) -> str:
    """27_000_000 -> '27.0㎡ (8.2평)'"""
    m2 = mm2 / 1_000_000
    return f"{m2:.1f}㎡ ({m2 / SQUARE_METRES_PER_PYEONG:.1f}평)"
