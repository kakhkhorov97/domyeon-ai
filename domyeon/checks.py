"""Check that a layout is physically possible: rooms stay inside and do not overlap."""

from itertools import combinations

from shapely.geometry import box

from .models import Layout, PlacedRoom
from .units import format_area


def room_shape(room: PlacedRoom):
    return box(room.x, room.y, room.x + room.width, room.y + room.depth)


def find_problems(layout: Layout) -> list[str]:
    """Return a readable message for each problem. An empty list means the layout is fine."""
    problems = []
    outline = box(0, 0, layout.building.width, layout.building.depth)
    shapes = [(room, room_shape(room)) for room in layout.rooms]

    for room, shape in shapes:
        if not outline.contains(shape):
            problems.append(f"{room.name} goes outside the building")

    # Rooms may share a wall; only a shared area counts as an overlap.
    for (a, shape_a), (b, shape_b) in combinations(shapes, 2):
        overlap_mm2 = round(shape_a.intersection(shape_b).area)
        if overlap_mm2 > 0:
            problems.append(f"{a.name} and {b.name} overlap by {format_area(overlap_mm2)}")

    return problems
