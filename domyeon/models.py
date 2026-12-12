"""Data models. Lengths are whole millimetres, as on Korean drawings (see units.py)."""

import json
from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, ValidationError

from .units import parse_length

SCHEMA_VERSION = 1

Length = Annotated[int, BeforeValidator(parse_length)]
Position = Annotated[Length, Field(ge=0)]
Size = Annotated[Length, Field(gt=0)]


class _Model(BaseModel):
    # frozen: a model never changes after it is made; forbid: a misspelt key is an error, not ignored
    model_config = ConfigDict(frozen=True, extra="forbid")


class Building(_Model):
    """The outside size of the building (one floor, rectangular)."""

    width: Size
    depth: Size


class PlacedRoom(_Model):
    """A room with its position. x and y are measured from the building's bottom-left corner."""

    name: str = Field(min_length=1)
    x: Position
    y: Position
    width: Size
    depth: Size

    @property
    def area_mm2(self) -> int:
        return self.width * self.depth


class Layout(_Model):
    """One proposed floor plan: the building and where each room is."""

    schema_version: int = SCHEMA_VERSION
    building: Building
    rooms: tuple[PlacedRoom, ...]


class PlanFileError(Exception):
    """A plan file that cannot be used, with a message in Korean written for people, not programmers."""


def load_layout(path: str | Path) -> Layout:
    path = Path(path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise PlanFileError(f"'{path}' 파일을 찾을 수 없습니다. 파일 이름과 폴더를 확인해 주세요.") from None
    except json.JSONDecodeError as error:
        raise PlanFileError(
            f"'{path}'은(는) 올바른 JSON이 아닙니다({error.lineno}번째 줄). 쉼표나 따옴표가 빠졌는지 확인해 주세요."
        ) from None

    try:
        return Layout.model_validate(data)
    except ValidationError as error:
        lines = [_describe(e, data) for e in error.errors()]
        raise PlanFileError(f"'{path}'에 문제가 있습니다:\n" + "\n".join(f"  - {line}" for line in lines)) from None


FIELD_NAMES = {"building": "건물", "rooms": "실 목록", "name": "실명",
               "width": "가로", "depth": "세로", "x": "x 위치", "y": "y 위치"}

MESSAGES = {
    "missing": "값이 없습니다",
    "extra_forbidden": "알 수 없는 항목입니다 (철자를 확인해 주세요)",
    "greater_than": "0보다 커야 합니다",
    "greater_than_equal": "0 이상이어야 합니다",
    "string_too_short": "비어 있을 수 없습니다",
}


def _describe(error: dict, data: object) -> str:
    """Turn one Pydantic error into a short Korean sentence such as '실 "주방", 가로: ...'."""
    loc = error["loc"]
    message = MESSAGES.get(error["type"], error["msg"].removeprefix("Value error, "))

    def field(part) -> str:
        return FIELD_NAMES.get(str(part), str(part))
    if len(loc) >= 2 and loc[0] == "rooms" and isinstance(loc[1], int):
        try:
            name = data["rooms"][loc[1]].get("name") or f"{loc[1] + 1}번째"
        except (KeyError, IndexError, TypeError, AttributeError):
            name = f"{loc[1] + 1}번째"
        where = f'실 "{name}"' + (f", {field(loc[2])}" if len(loc) > 2 else "")
    else:
        where = " ".join(field(part) for part in loc) or "파일"
    return f"{where}: {message}"
