import json

import pytest
from pydantic import ValidationError

from domyeon.models import Building, PlacedRoom, PlanFileError, load_layout


def write_plan(tmp_path, data):
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def test_room_sizes_are_stored_in_millimetres():
    room = PlacedRoom(name="A", x=0, y="1.5 m", width=4, depth=3)
    assert (room.y, room.width, room.area_mm2) == (1500, 4000, 12_000_000)


def test_rejects_zero_width():
    with pytest.raises(ValidationError):
        Building(width=0, depth=8)


def test_rejects_misspelt_keys():
    with pytest.raises(ValidationError):
        Building(width=10, depht=8)


def test_loads_example():
    layout = load_layout("examples/house.json")
    assert (layout.building.width, layout.building.depth, len(layout.rooms)) == (10000, 8000, 5)
    assert layout.schema_version == 1


def test_missing_file_gives_a_plain_message():
    with pytest.raises(PlanFileError, match="Can't find the file"):
        load_layout("no-such-plan.json")


def test_broken_json_gives_a_plain_message(tmp_path):
    path = tmp_path / "plan.json"
    path.write_text('{"building": {"width": 10,}', encoding="utf-8")
    with pytest.raises(PlanFileError, match="not valid JSON"):
        load_layout(path)


def test_problems_name_the_room_and_the_field(tmp_path):
    path = write_plan(tmp_path, {
        "building": {"width": 10, "depth": 8},
        "rooms": [{"name": "Kitchen", "x": 0, "y": 0, "width": "wide", "depth": 4}],
    })
    with pytest.raises(PlanFileError, match='Room "Kitchen", width: \'wide\' is not a length'):
        load_layout(path)


def test_missing_rooms_is_reported(tmp_path):
    path = write_plan(tmp_path, {"building": {"width": 10, "depth": 8}})
    with pytest.raises(PlanFileError, match="rooms: is missing"):
        load_layout(path)
