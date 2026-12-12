import pytest

from domyeon.units import format_area, format_mm, parse_length


@pytest.mark.parametrize(
    "typed, mm",
    [(3600, 3600), ("3600", 3600), ("10,000", 10000), ("4500 mm", 4500), ("4.5m", 4500),
     ("4.5 M", 4500), ("4.5미터", 4500), ("350cm", 3500), ("350 센티", 3500), (0, 0)],
)
def test_reads_millimetres_by_default_and_other_units_when_written(typed, mm):
    assert parse_length(typed) == mm


@pytest.mark.parametrize("typed", ["열", "", "4.5km", True, None, -3, "-3"])
def test_rejects_things_that_are_not_lengths(typed):
    with pytest.raises(ValueError):
        parse_length(typed)


def test_small_plain_number_suggests_metres():
    with pytest.raises(ValueError, match="'10m'"):
        parse_length(10)


def test_formats_millimetres_like_a_drawing():
    assert format_mm(10000) == "10,000"


def test_formats_area_in_square_metres_and_pyeong():
    assert format_area(27_000_000) == "27.0㎡ (8.2평)"
