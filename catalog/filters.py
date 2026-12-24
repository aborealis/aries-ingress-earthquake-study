"""Fixed filters of the catalog (article, section 2.1.2).

The filters use no quantity estimated from the data, so they are the same
for every block of years.
"""

import math
from collections.abc import Callable

import pandas as pd

MIN_MAGNITUDE = 5.5
MAX_DEPTH_KM = 300.0
MAX_ABS_LATITUDE = 55.0
DUPLICATE_MAX_DISTANCE_KM = 10.0
DUPLICATE_MAX_TIME = pd.Timedelta(days=1)

INCOMPLETE_RECORD_COLUMNS = ['time', 'latitude', 'longitude', 'magnitude']
EARTH_RADIUS_KM = 6371.0


def keep_magnitude_at_least(
    events: pd.DataFrame,
    min_magnitude: float = MIN_MAGNITUDE
) -> pd.DataFrame:
    """Keeps the events with magnitude of min_magnitude or more."""
    return events[events['magnitude'] >= min_magnitude]


def keep_depth_at_most(
    events: pd.DataFrame,
    max_depth_km: float = MAX_DEPTH_KM
) -> pd.DataFrame:
    """Keeps the events at a depth of max_depth_km or less.

    An event without a known depth does not pass.
    """
    return events[events['depth_km'] <= max_depth_km]


def drop_incomplete_records(events: pd.DataFrame) -> pd.DataFrame:
    """Removes the records without time, coordinates or magnitude."""
    return events.dropna(subset=INCOMPLETE_RECORD_COLUMNS)


def drop_duplicates(events: pd.DataFrame) -> pd.DataFrame:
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
            distance = _distance_km(
                latitudes[earlier], longitudes[earlier],
                latitudes[later], longitudes[later],
            )
            if distance < DUPLICATE_MAX_DISTANCE_KM:
                _join_groups(group_of_record, earlier, later)
    by_time['group'] = group_of_record

    best_record_first = ['magnitude', 'time', 'event_id']
    ranked = by_time.sort_values(
        ['group', *best_record_first],
        ascending=[True, False, True, True],
        kind='stable',
    )
    return events.loc[ranked.drop_duplicates('group').index]


def keep_within_latitude_band(
    events: pd.DataFrame,
    max_abs_latitude: float = MAX_ABS_LATITUDE
) -> pd.DataFrame:
    """Keeps the events with |latitude| below max_abs_latitude."""
    return events[events['latitude'].abs() < max_abs_latitude]


def apply_fixed_filters(
    events: pd.DataFrame,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Applies the fixed filters one after another, as in article 2.1.2.

    Returns the events that pass all of them and, for each filter, the
    number of records it removed.
    """
    filters: tuple[tuple[str, Callable[[pd.DataFrame], pd.DataFrame]], ...] = (
        ('smaller than Mw 5.5', keep_magnitude_at_least),
        ('deeper than 300 km', keep_depth_at_most),
        ('incomplete records', drop_incomplete_records),
        ('duplicate records', drop_duplicates),
        ('at |latitude| of 55° and beyond', keep_within_latitude_band),
    )
    removed: dict[str, int] = {}
    remaining = events
    for removed_name, keep_passing in filters:
        passing = keep_passing(remaining)
        removed[removed_name] = len(remaining) - len(passing)
        remaining = passing
    return remaining, removed


def _distance_km(
    latitude_1: float, longitude_1: float,
    latitude_2: float, longitude_2: float,
) -> float:
    """Distance between two points on the surface of the Earth."""
    (
        latitude_1,
        longitude_1
    ) = (
        math.radians(latitude_1),
        math.radians(longitude_1)
    )
    (
        latitude_2,
        longitude_2
    ) = (
        math.radians(latitude_2),
        math.radians(longitude_2)
    )
    d_latitude = latitude_2 - latitude_1
    d_longitude = longitude_2 - longitude_1
    haversine = (
        math.sin(d_latitude / 2) ** 2
        + math.cos(latitude_1) * math.cos(latitude_2)
        * math.sin(d_longitude / 2) ** 2
    )
    central_angle = 2 * math.asin(math.sqrt(haversine))
    return EARTH_RADIUS_KM * central_angle


def _join_groups(group_of_record: list[int], first: int, second: int) -> None:
    """Joins the groups of the records at two positions into one group.

    group_of_record[i] is the position of the earliest record of the group
    of the record at position i. Both joined groups take the earlier of
    their two earliest records as their common record; group_of_record is
    changed in place.
    """
    joined_groups = {group_of_record[first], group_of_record[second]}
    for position, group in enumerate(group_of_record):
        if group in joined_groups:
            group_of_record[position] = min(joined_groups)
