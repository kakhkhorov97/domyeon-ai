import json

import pytest
from pydantic import ValidationError

from domyeon.models import Building, PlacedRoom, PlanFileError, load_layout


def write_plan(tmp_path, data):
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def test_room_sizes_are_stored_in_millimetres():
    room = PlacedRoom(name="A", x=0, y="1.5m", width=4000, depth=3000)
    assert (room.y, room.width, room.area_mm2) == (1500, 4000, 12_000_000)


def test_rejects_zero_width():
    with pytest.raises(ValidationError):
        Building(width=0, depth=8000)


def test_rejects_misspelt_keys():
    with pytest.raises(ValidationError):
        Building(width=10000, depht=8000)


def test_loads_example():
    layout = load_layout("examples/house.json")
    assert (layout.building.width, layout.building.depth, len(layout.rooms)) == (10000, 8000, 5)
    assert layout.schema_version == 1


def test_missing_file_gives_a_plain_message():
    with pytest.raises(PlanFileError, match="파일을 찾을 수 없습니다"):
        load_layout("no-such-plan.json")


def test_broken_json_gives_a_plain_message(tmp_path):
    path = tmp_path / "plan.json"
    path.write_text('{"building": {"width": 10000,}', encoding="utf-8")
    with pytest.raises(PlanFileError, match="올바른 JSON이 아닙니다"):
        load_layout(path)


def test_problems_name_the_room_and_the_field(tmp_path):
    path = write_plan(tmp_path, {
        "building": {"width": 10000, "depth": 8000},
        "rooms": [{"name": "주방", "x": 0, "y": 0, "width": "넓게", "depth": 4000}],
    })
    with pytest.raises(PlanFileError, match=r"실 \"주방\", 가로: '넓게'은\(는\) 길이가 아닙니다"):
        load_layout(path)


def test_missing_rooms_is_reported(tmp_path):
    path = write_plan(tmp_path, {"building": {"width": 10000, "depth": 8000}})
    with pytest.raises(PlanFileError, match="실 목록: 값이 없습니다"):
        load_layout(path)
