"""Tests of catalog.geo_grid."""

from catalog.geo_grid import add_cell_centers
from tests.events import make_events

NOON = '2019-01-20 12:00'


def cell_centers(latitude: float, longitude: float) -> tuple[float, float]:
    """Centre of the cell holding the point."""
    events = make_events((1, NOON, latitude, longitude, 10.0, 5.5))
    event_with_cell = add_cell_centers(events).iloc[0]
    return event_with_cell['cell_latitude'], event_with_cell['cell_longitude']


def test_point_near_origin_is_in_the_cell_with_centre_1_1() -> None:
    assert cell_centers(0.0, 0.0) == (1.0, 1.0)
    assert cell_centers(1.9, 1.9) == (1.0, 1.0)


def test_point_south_and_west_of_origin_is_in_the_cell_with_centre_minus_1() -> None:
    assert cell_centers(-0.1, -0.1) == (-1.0, -1.0)
    assert cell_centers(-2.0, -2.0) == (-1.0, -1.0)


def test_point_on_cell_boundary_starts_the_cell_it_belongs_to() -> None:
    assert cell_centers(2.0, -2.0) == (3.0, -1.0)
    assert cell_centers(52.0, 178.0) == (53.0, 179.0)
