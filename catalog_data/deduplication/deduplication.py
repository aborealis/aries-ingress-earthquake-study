"""One event of each group: the best one (article, sections 2.1.2 and 2.1.4)."""

from helpers.geo_grid import CELL_COLUMNS
from helpers.type_annotations import Events, EventsWithYearAndCell

BEST_EVENT_FIRST = ['magnitude', 'time', 'event_id']


def keep_best_event_of_each_group(
    events: Events,
    group_columns: list[str],
) -> Events:
    """Keeps the best event of each group named by group_columns.

    The best event has the largest magnitude; among equal magnitudes it is
    the earliest one; among equal times it is the event with the smallest
    event_id.
    """
    ranking = [*group_columns, *BEST_EVENT_FIRST]
    ascending = [True] * len(group_columns) + [False, True, True]
    ranked = events.sort_values(ranking, ascending=ascending, kind='stable')
    return events.loc[ranked.drop_duplicates(group_columns).index]


def keep_one_event_per_cell_year(
    events: EventsWithYearAndCell,
) -> EventsWithYearAndCell:
    """Keeps one event of each cell and astronomical year.

    The groups are the cells with the astronomical years (article, section
    2.1.4); the kept event is the best event of the group.
    """
    return keep_best_event_of_each_group(
        events, [*CELL_COLUMNS, 'astronomical_year'])
