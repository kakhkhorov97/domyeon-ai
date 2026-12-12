"""Turn the sizes people type into millimetres, and show areas the way people think of them.

Inside the program every length is a whole number of millimetres. People never have to type
millimetres: a plain number means metres, and "cm" or "mm" can be written when wanted.
"""

import re

MM_PER_UNIT = {"m": 1000, "cm": 10, "mm": 1}
SQUARE_METRES_PER_PYEONG = 400 / 121  # 1 평 is about 3.3058 m²

# No building is a kilometre wide, so a bigger number without a unit is almost
# always millimetres typed by mistake.
LARGEST_PLAIN_METRES = 1000

_LENGTH = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*(m|cm|mm)?\s*$", re.IGNORECASE)


def parse_length(value: object) -> int:
    """Read a length such as 10, 4.5, "4.5 m", "350 cm" or "4500 mm" and return millimetres."""
    if isinstance(value, bool):
        raise ValueError(f"{value} is not a length")
    if isinstance(value, (int, float)):
        number, unit = float(value), None
    elif isinstance(value, str) and (match := _LENGTH.match(value)):
        number, unit = float(match.group(1)), match.group(2)
    else:
        raise ValueError(f"'{value}' is not a length. Write it in metres, like 10 or 4.5 m")

    if number < 0:
        raise ValueError(f"{value} is below zero")
    if unit is None and number > LARGEST_PLAIN_METRES:
        raise ValueError(
            f"{number:g} metres is far too big. If you meant millimetres, "
            f"write '{number:g} mm' or {number / 1000:g} (metres)"
        )
    return round(number * MM_PER_UNIT[(unit or "m").lower()])


def format_length(mm: int) -> str:
    """4500 -> '4.5 m'"""
    return f"{mm / 1000:g} m"


def format_area(mm2: int) -> str:
    """27_000_000 -> '27.0 m² · 8.2 평'"""
    m2 = mm2 / 1_000_000
    return f"{m2:.1f} m² · {m2 / SQUARE_METRES_PER_PYEONG:.1f} 평"
