"""Check that a layout is physically possible: rooms stay inside and do not overlap."""

from itertools import combinations

from shapely.geometry import box

from .models import Building, Room


def room_shape(room: Room):
    return box(room.x, room.y, room.x + room.width, room.y + room.depth)


def find_problems(building: Building) -> list[str]:
    """Return a readable message for each problem. An empty list means the layout is fine."""
    problems = []
    outline = box(0, 0, building.width, building.depth)
    shapes = [(room, room_shape(room)) for room in building.rooms]

    for room, shape in shapes:
        if not outline.contains(shape):
            problems.append(f"{room.name} goes outside the building")

    # Rooms may share a wall; only a shared area counts as an overlap.
    for (a, shape_a), (b, shape_b) in combinations(shapes, 2):
        overlap_m2 = shape_a.intersection(shape_b).area / 1_000_000
        if overlap_m2 > 0:
            problems.append(f"{a.name} and {b.name} overlap by {overlap_m2:.2f} m²")

    return problems
