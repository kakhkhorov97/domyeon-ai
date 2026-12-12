import pytest

from domyeon.units import format_area, format_length, parse_length


@pytest.mark.parametrize(
    "typed, mm",
    [(10, 10000), (4.5, 4500), ("10", 10000), ("4.5 m", 4500), ("4.5M", 4500),
     ("350 cm", 3500), ("4500 mm", 4500), (0, 0)],
)
def test_reads_lengths_in_metres_by_default(typed, mm):
    assert parse_length(typed) == mm


@pytest.mark.parametrize("typed", ["ten", "", "4,5", True, None, -3, "-3"])
def test_rejects_things_that_are_not_lengths(typed):
    with pytest.raises(ValueError):
        parse_length(typed)


def test_large_number_without_unit_suggests_millimetres():
    with pytest.raises(ValueError, match="10000 mm"):
        parse_length(10000)


def test_formats_length_in_metres():
    assert format_length(4500) == "4.5 m"
    assert format_length(10000) == "10 m"


def test_formats_area_in_square_metres_and_pyeong():
    assert format_area(27_000_000) == "27.0 m² · 8.2 평"
