from domyeon.checks import find_problems
from domyeon.models import Building, Layout, PlacedRoom, load_layout


def layout(width, depth, *rooms):
    """rooms are (name, x, y, width, depth) in metres."""
    placed = tuple(PlacedRoom(name=n, x=x, y=y, width=w, depth=d) for n, x, y, w, d in rooms)
    return Layout(building=Building(width=width, depth=depth), rooms=placed)


def test_example_has_no_problems():
    assert find_problems(load_layout("examples/house.json")) == []


def test_rooms_sharing_a_wall_are_fine():
    assert find_problems(layout(10, 4, ("A", 0, 0, 5, 4), ("B", 5, 0, 5, 4))) == []


def test_room_outside_the_building():
    assert find_problems(layout(10, 4, ("A", 8, 0, 3, 4))) == ["A goes outside the building"]


def test_overlapping_rooms():
    problems = find_problems(layout(10, 4, ("A", 0, 0, 6, 4), ("B", 5, 0, 5, 4)))
    assert problems == ["A and B overlap by 4.0 m² · 1.2 평"]
