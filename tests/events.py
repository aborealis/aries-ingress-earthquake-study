"""Event tables for the tests."""

import pandas as pd

from helpers.type_annotations import Events

EventRow = tuple[int, str, float, float, float, float]
"""One event: (event_id, time, latitude, longitude, depth_km, magnitude)."""

EVENT_COLUMNS = [
    'event_id', 'time', 'latitude', 'longitude', 'depth_km', 'magnitude',
]

COLUMN_TYPES: dict[str, str] = {
    'time': 'datetime64[ns]',
    'latitude': 'float64',
    'longitude': 'float64',
    'depth_km': 'float64',
    'magnitude': 'float64',
}


def make_events(*rows: EventRow) -> Events:
    """Builds an event table from rows, in their order."""
    return pd.DataFrame(rows, columns=EVENT_COLUMNS).astype(COLUMN_TYPES)
