from domyeon.checks import find_problems
from domyeon.models import Building, Room, load_building


def test_example_has_no_problems():
    assert find_problems(load_building("examples/house.json")) == []


def test_rooms_sharing_a_wall_are_fine():
    rooms = (Room("A", 0, 0, 5000, 4000), Room("B", 5000, 0, 5000, 4000))
    assert find_problems(Building(10000, 4000, rooms)) == []


def test_room_outside_the_building():
    rooms = (Room("A", 8000, 0, 3000, 4000),)
    assert find_problems(Building(10000, 4000, rooms)) == ["A goes outside the building"]


def test_overlapping_rooms():
    rooms = (Room("A", 0, 0, 6000, 4000), Room("B", 5000, 0, 5000, 4000))
    assert find_problems(Building(10000, 4000, rooms)) == ["A and B overlap by 4.00 m²"]
