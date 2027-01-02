"""Tests of catalog_data.filtering.filters."""

from catalog_data.filtering.filters import (
    apply_fixed_filters,
    drop_duplicates,
    drop_incomplete_records,
    keep_depth_at_most,
    keep_magnitude_at_least,
    keep_within_latitude_band,
)
from helpers.type_annotations import Events
from tests.events import EventRow, make_events

NOON = '2019-01-20 12:00'
POINT = (10.0, 20.0, 10.0)
"""Latitude, longitude and depth of a place with a shallow event."""


def event(event_id: int, time: str, magnitude: float) -> EventRow:
    """An event of the given magnitude at POINT."""
    return (event_id, time, *POINT, magnitude)


def sorted_ids(events: Events) -> list[int]:
    return sorted(events['event_id'])


def test_small_events_do_not_pass() -> None:
    events = make_events(
        event(1, NOON, 5.4), event(2, NOON, 5.5), event(3, NOON, 6.0),
    )
    assert sorted_ids(keep_magnitude_at_least(events)) == [2, 3]


def test_deep_events_do_not_pass() -> None:
    events = make_events(
        event(1, NOON, 5.5),
        (2, NOON, 10.0, 20.0, 301.0, 5.5),
    )
    assert sorted_ids(keep_depth_at_most(events)) == [1]


def test_event_without_depth_does_not_pass() -> None:
    events = make_events(
        (1, NOON, 10.0, 20.0, float('nan'), 5.5),
        event(2, NOON, 5.5),
    )
    assert sorted_ids(keep_depth_at_most(events)) == [2]


def test_events_at_55_degrees_and_beyond_do_not_pass() -> None:
    events = make_events(
        (1, NOON, 54.9, 20.0, 10.0, 5.5),
        (2, NOON, 55.0, 20.0, 10.0, 5.5),
        (3, NOON, -54.9, 20.0, 10.0, 5.5),
        (4, NOON, -55.1, 20.0, 10.0, 5.5),
    )
    assert sorted_ids(keep_within_latitude_band(events)) == [1, 3]


def test_record_without_magnitude_is_removed() -> None:
    events = make_events(
        (1, NOON, 10.0, 20.0, 10.0, float('nan')),
        event(2, NOON, 5.5),
    )
    assert sorted_ids(drop_incomplete_records(events)) == [2]


def test_records_closer_than_10_km_and_within_a_day_are_duplicates() -> None:
    # 0.05° of latitude is about 5.6 km.
    events = make_events(
        event(1, '2019-01-20 12:00', 5.5),
        (2, '2019-01-20 13:00', 10.05, 20.0, 10.0, 5.6),
    )
    assert sorted_ids(drop_duplicates(events)) == [2]


def test_records_farther_apart_than_10_km_are_no_duplicates() -> None:
    # 0.1° of latitude is about 11.1 km.
    events = make_events(
        event(1, '2019-01-20 12:00', 5.5),
        (2, '2019-01-20 13:00', 10.1, 20.0, 10.0, 5.6),
    )
    assert sorted_ids(drop_duplicates(events)) == [1, 2]


def test_records_a_day_apart_are_no_duplicates() -> None:
    events = make_events(
        event(1, '2019-01-20 12:00', 5.5),
        event(2, '2019-01-21 12:00', 5.6),
    )
    assert sorted_ids(drop_duplicates(events)) == [1, 2]


def test_duplicates_with_equal_magnitude_keep_the_earliest() -> None:
    events = make_events(
        event(2, '2019-01-20 13:00', 5.5),
        event(1, '2019-01-20 12:00', 5.5),
    )
    assert sorted_ids(drop_duplicates(events)) == [1]


def test_records_joined_through_a_third_one_form_one_group() -> None:
    # Each record is within 10 km and a day of the next one.
    events = make_events(
        event(1, '2019-01-20 12:00', 5.5),
        (2, '2019-01-20 13:00', 10.05, 20.0, 10.0, 5.6),
        (3, '2019-01-20 14:00', 10.10, 20.0, 10.0, 5.7),
    )
    assert sorted_ids(drop_duplicates(events)) == [3]


def test_fixed_filters_report_what_each_of_them_removed() -> None:
    events = make_events(
        event(1, NOON, 5.4),
        (2, NOON, 10.0, 20.0, 350.0, 5.5),
        (3, NOON, float('nan'), 20.0, 10.0, 5.5),
        (4, NOON, 60.0, 20.0, 10.0, 5.5),
        event(5, NOON, 5.5),
    )
    cleaned_events, removed = apply_fixed_filters(events)
    assert sorted_ids(cleaned_events) == [5]
    assert removed == {
        'smaller than Mw 5.5': 1,
        'deeper than 300 km': 1,
        'incomplete records': 1,
        'duplicate records': 0,
        'at |latitude| of 55° and beyond': 1,
    }
