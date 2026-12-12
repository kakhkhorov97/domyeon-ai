from domyeon.checks import find_problems
from domyeon.models import Building, Layout, PlacedRoom, load_layout


def layout(width, depth, *rooms):
    """rooms are (name, x, y, width, depth) in millimetres."""
    placed = tuple(PlacedRoom(name=n, x=x, y=y, width=w, depth=d) for n, x, y, w, d in rooms)
    return Layout(building=Building(width=width, depth=depth), rooms=placed)


def test_example_has_no_problems():
    assert find_problems(load_layout("examples/house.json")) == []


def test_rooms_sharing_a_wall_are_fine():
    assert find_problems(layout(10000, 4000, ("A", 0, 0, 5000, 4000), ("B", 5000, 0, 5000, 4000))) == []


def test_room_outside_the_building():
    assert find_problems(layout(10000, 4000, ("A", 8000, 0, 3000, 4000))) == ["A이(가) 건물 밖으로 나갑니다"]


def test_overlapping_rooms():
    problems = find_problems(layout(10000, 4000, ("A", 0, 0, 6000, 4000), ("B", 5000, 0, 5000, 4000)))
    assert problems == ["A와(과) B이(가) 4.0㎡ (1.2평) 겹칩니다"]
