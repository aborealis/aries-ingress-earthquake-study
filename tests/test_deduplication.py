"""Tests of catalog_data.deduplication.deduplication."""

from catalog_data.deduplication.deduplication import (
    keep_one_event_per_cell_year,
)
from helpers.astronomical_years import add_astronomical_year
from helpers.geo_grid import add_cell_centers
from helpers.type_annotations import Events
from tests.events import EventRow, make_events


def event_in_cell(event_id: int, time: str, magnitude: float) -> EventRow:
    """An event inside the cell with centre (1, 1)."""
    return (event_id, time, 0.9, 0.9, 10.0, magnitude)


def kept_ids(events: Events) -> list[int]:
    """Ids of the events kept once the table carries cells and years."""
    located_events = add_astronomical_year(add_cell_centers(events))
    return sorted(keep_one_event_per_cell_year(located_events)['event_id'])


def test_cell_year_keeps_its_largest_event() -> None:
    events = make_events(
        event_in_cell(1, '2019-05-20 12:00', 5.5),
        event_in_cell(2, '2019-06-20 12:00', 6.1),
    )
    assert kept_ids(events) == [2]


def test_cell_year_with_equal_magnitudes_keeps_the_earliest_event() -> None:
    events = make_events(
        event_in_cell(2, '2019-06-20 12:00', 5.5),
        event_in_cell(1, '2019-05-20 12:00', 5.5),
    )
    assert kept_ids(events) == [1]


def test_cell_year_with_equal_magnitudes_and_times_keeps_the_smallest_id() -> None:
    events = make_events(
        event_in_cell(2, '2019-05-20 12:00', 5.5),
        event_in_cell(1, '2019-05-20 12:00', 5.5),
    )
    assert kept_ids(events) == [1]


def test_events_in_different_cells_are_all_kept() -> None:
    events = make_events(
        event_in_cell(1, '2019-05-20 12:00', 5.5),
        (2, '2019-05-20 12:00', 3.0, 0.9, 10.0, 5.5),
    )
    assert kept_ids(events) == [1, 2]
