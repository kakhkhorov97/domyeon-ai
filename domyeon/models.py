"""Data models. All lengths are in millimetres, the usual unit on drawings."""

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Room:
    name: str
    x: int  # distance from the building's left wall
    y: int  # distance from the building's bottom wall
    width: int
    depth: int

    def __post_init__(self):
        if self.width <= 0 or self.depth <= 0:
            raise ValueError(f"{self.name}: width and depth must be positive")

    @property
    def area_m2(self) -> float:
        return self.width * self.depth / 1_000_000


@dataclass(frozen=True)
class Building:
    width: int
    depth: int
    rooms: tuple[Room, ...]

    def __post_init__(self):
        if self.width <= 0 or self.depth <= 0:
            raise ValueError("Building width and depth must be positive")


def load_building(path: str | Path) -> Building:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    rooms = tuple(Room(**room) for room in data["rooms"])
    return Building(width=data["width"], depth=data["depth"], rooms=rooms)
