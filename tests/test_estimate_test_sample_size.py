"""Tests of planning.estimate_test_sample_size."""

from helpers.astronomical_years import add_astronomical_year
from helpers.geo_grid import add_cell_centers
from helpers.type_annotations import Cell
from planning.estimate_test_sample_size import BlockCounts, count_test_block
from tests.events import EventRow, make_events

CELL_1_1 = (0.9, 0.9)
CELL_3_1 = (2.0, 0.9)
CELL_1_3 = (0.9, 2.0)
POINT_DEPTH = 10.0


def event(event_id: int, time: str, cell: Cell) -> EventRow:
    return (event_id, time, cell[0], cell[1], POINT_DEPTH, 5.5)


def test_test_block_counts_events_cells_and_cell_years() -> None:
    events = make_events(
        # Two events of one cell-year: one candidate for a positive example.
        event(1, '2019-04-20 03:00', CELL_1_1),
        event(2, '2019-05-20 03:00', CELL_1_1),
        # The same cell in another astronomical year.
        event(3, '2020-04-20 03:00', CELL_1_1),
        # Another cell.
        event(4, '2019-04-20 03:00', CELL_3_1),
        # Astronomical year 2013: before the ingress of 2014.
        event(5, '2014-03-01 03:00', CELL_1_3),
        # Astronomical year 2022: after the ingress of 2022.
        event(6, '2022-04-20 03:00', CELL_1_3),
    )
    events = add_astronomical_year(add_cell_centers(events))

    assert count_test_block(events) == BlockCounts(events=4, cells=2, cell_years=3)
