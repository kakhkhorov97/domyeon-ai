import pytest

from domyeon.models import Room, load_building


def test_area_is_in_square_metres():
    assert Room("A", 0, 0, 4000, 3000).area_m2 == 12


def test_rejects_zero_width():
    with pytest.raises(ValueError):
        Room("A", 0, 0, 0, 3000)


def test_loads_example():
    building = load_building("examples/house.json")
    assert (building.width, building.depth, len(building.rooms)) == (10000, 8000, 5)
