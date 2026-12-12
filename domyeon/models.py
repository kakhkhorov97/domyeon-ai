"""Data models. Lengths are stored as whole millimetres; people type them in metres (see units.py)."""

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
    """A plan file that cannot be used, with a message written for people, not programmers."""


def load_layout(path: str | Path) -> Layout:
    path = Path(path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise PlanFileError(f"Can't find the file '{path}'. Check the name and the folder.") from None
    except json.JSONDecodeError as error:
        raise PlanFileError(
            f"'{path}' is not valid JSON (line {error.lineno}). Check for a missing comma or quote."
        ) from None

    try:
        return Layout.model_validate(data)
    except ValidationError as error:
        lines = [_describe(e, data) for e in error.errors()]
        raise PlanFileError(f"'{path}' has problems:\n" + "\n".join(f"  - {line}" for line in lines)) from None


def _describe(error: dict, data: object) -> str:
    """Turn one Pydantic error into a short sentence such as 'Room "Kitchen", width: ...'."""
    loc = error["loc"]
    message = error["msg"].removeprefix("Value error, ")
    if error["type"] == "missing":
        message = "is missing"
    elif error["type"] == "extra_forbidden":
        message = "is not a known setting (check the spelling)"

    if len(loc) >= 2 and loc[0] == "rooms" and isinstance(loc[1], int):
        try:
            name = data["rooms"][loc[1]].get("name") or f"number {loc[1] + 1}"
        except (KeyError, IndexError, TypeError, AttributeError):
            name = f"number {loc[1] + 1}"
        where = f'Room "{name}"' + (f", {loc[2]}" if len(loc) > 2 else "")
    else:
        where = " ".join(str(part) for part in loc) or "The file"
    return f"{where}: {message}"
