"""One event per cell and astronomical year (article, section 2.1.4)."""

import pandas as pd

from catalog.geo_grid import CELL_COLUMNS


def keep_one_event_per_cell_year(events: pd.DataFrame) -> pd.DataFrame:
    """Keeps one event of each cell and astronomical year.

    The kept event has the largest magnitude; among equal magnitudes it is
    the earliest one; among equal times it is the event with the smallest
    event_id.
    """
    best_event_first = ['magnitude', 'time', 'event_id']
    ranked = events.sort_values(
        [*CELL_COLUMNS, 'astronomical_year', *best_event_first],
        ascending=[True, True, True, False, True, True],
        kind='stable',
    )
    cell_and_year = [*CELL_COLUMNS, 'astronomical_year']
    return events.loc[ranked.drop_duplicates(cell_and_year).index]
