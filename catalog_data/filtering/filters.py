"""Fixed filters of the catalog (article, section 2.1.2).

The filters use no quantity estimated from the data, so they are the same
for every block of years.
"""

from collections.abc import Callable

import pandas as pd

from catalog_data.deduplication.deduplication import (
    keep_best_event_of_each_group,
)
from catalog_data.helpers.distance import distance_km
from helpers.type_annotations import Events, RemovedCounts

MIN_MAGNITUDE = 5.5
MAX_DEPTH_KM = 300.0
MAX_ABS_LATITUDE = 55.0
DUPLICATE_MAX_DISTANCE_KM = 10.0
DUPLICATE_MAX_TIME = pd.Timedelta(days=1)

INCOMPLETE_RECORD_COLUMNS = ['time', 'latitude', 'longitude', 'magnitude']


def keep_magnitude_at_least(
    events: Events,
    min_magnitude: float = MIN_MAGNITUDE
) -> Events:
    """Keeps the events with magnitude of min_magnitude or more."""
    return events[events['magnitude'] >= min_magnitude]


def keep_depth_at_most(
    events: Events,
    max_depth_km: float = MAX_DEPTH_KM
) -> Events:
    """Keeps the events at a depth of max_depth_km or less.

    An event without a known depth does not pass.
    """
    return events[events['depth_km'] <= max_depth_km]


def drop_incomplete_records(events: Events) -> Events:
    """Removes the records without time, coordinates or magnitude."""
    return events.dropna(subset=INCOMPLETE_RECORD_COLUMNS)


def drop_duplicates(events: Events) -> Events:
    """Keeps one record among the records that describe one earthquake.

    Two records belong together when their epicentres are less than
    DUPLICATE_MAX_DISTANCE_KM apart and their times less than
    DUPLICATE_MAX_TIME apart. Records joined directly or through other
    records form a group. A group is kept as its record with the largest
    magnitude; among equal magnitudes as the earliest one; among equal
    times as the record with the smallest event_id.
    """
    by_time = events.sort_values('time', kind='stable')
    times = by_time['time'].to_numpy()
    latitudes = by_time['latitude'].to_numpy(dtype=float)
    longitudes = by_time['longitude'].to_numpy(dtype=float)

    # group_of_record[i] names the group of the record at position i by the
    # position of the earliest record of that group.
    group_of_record = list(range(len(by_time)))
    for later in range(1, len(by_time)):
        for earlier in range(later - 1, -1, -1):
            if times[later] - times[earlier] >= DUPLICATE_MAX_TIME.to_timedelta64():
                break
            distance = distance_km(
                latitudes[earlier], longitudes[earlier],
                latitudes[later], longitudes[later],
            )
            if distance < DUPLICATE_MAX_DISTANCE_KM:
                _join_groups(group_of_record, earlier, later)
    by_time['group'] = group_of_record
    best_records = keep_best_event_of_each_group(by_time, ['group'])
    return events.loc[best_records.index]


def keep_within_latitude_band(
    events: Events,
    max_abs_latitude: float = MAX_ABS_LATITUDE
) -> Events:
    """Keeps the events with |latitude| below max_abs_latitude."""
    return events[events['latitude'].abs() < max_abs_latitude]


def apply_fixed_filters(
    events: Events,
) -> tuple[Events, RemovedCounts]:
    """Applies the fixed filters one after another, as in article 2.1.2.

    Returns the events that pass all of them and, for each filter, the
    number of records it removed.
    """
    filters: tuple[tuple[str, Callable[[Events], Events]], ...] = (
        ('smaller than Mw 5.5', keep_magnitude_at_least),
        ('deeper than 300 km', keep_depth_at_most),
        ('incomplete records', drop_incomplete_records),
        ('duplicate records', drop_duplicates),
        ('at |latitude| of 55° and beyond', keep_within_latitude_band),
    )
    removed: RemovedCounts = {}
    remaining = events
    for removed_name, keep_passing in filters:
        passing = keep_passing(remaining)
        removed[removed_name] = len(remaining) - len(passing)
        remaining = passing
    return remaining, removed


def _join_groups(group_of_record: list[int], first: int, second: int) -> None:
    """Joins the groups of the records at two positions into one group.

    Here group_of_record[i] is the position of the earliest record of the
    group of the record at position i. Both joined groups take the earlier of
    their two earliest records as their common record; group_of_record is
    changed in place.
    """
    joined_groups = {group_of_record[first], group_of_record[second]}
    for position, group in enumerate(group_of_record):
        if group in joined_groups:
            group_of_record[position] = min(joined_groups)
