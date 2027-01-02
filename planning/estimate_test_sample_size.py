"""Estimates the size of the test block of the experiment.

The script cleans the ISC-GEM catalog (fixed filters of article 2.1.2,
cells of the grid, astronomical years, one event per cell and year of
article 2.1.4) and counts what the test block, the astronomical years
2014–2021, holds.

The count is taken before declustering (article 2.1.3) and is an upper
estimate of the number of positive examples: declustering and the search
for a quiet year (article 2.2) can only remove candidates. The search for a
quiet year is not written yet.

Usage: python planning/estimate_test_sample_size.py

The catalog file is the constant CATALOG of helpers/experiment.py.
"""

import sys
from dataclasses import dataclass
from pathlib import Path

# Allow running this script directly (python planning/estimate_test_sample_size.py)
# in addition to the module form (python -m planning.estimate_test_sample_size).
if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from catalog_data.deduplication.deduplication import (
    keep_one_event_per_cell_year,
)
from catalog_data.filtering.filters import apply_fixed_filters
from catalog_data.raw_data.catalog_loader import load_iscgem
from helpers.astronomical_years import add_astronomical_year
from helpers.experiment import CATALOG
from helpers.geo_grid import CELL_COLUMNS, add_cell_centers
from helpers.type_annotations import EventsWithYearAndCell

FIRST_TEST_YEAR = 2014
LAST_TEST_YEAR = 2021


@dataclass(frozen=True)
class BlockCounts:
    """What the test block holds."""

    events: int
    """Events that passed the fixed filters."""

    cells: int
    """Cells with at least one such event."""

    cell_years: int
    """Cells and astronomical years with at least one such event."""


def count_test_block(events: EventsWithYearAndCell) -> BlockCounts:
    """Counts the events, the cells and the cell-years of the test block."""
    in_test_block = events['astronomical_year'].between(
        FIRST_TEST_YEAR, LAST_TEST_YEAR
    )
    test_events = events[in_test_block]
    one_per_cell_year = keep_one_event_per_cell_year(test_events)
    return BlockCounts(
        events=len(test_events),
        cells=len(test_events[CELL_COLUMNS].drop_duplicates()),
        cell_years=len(one_per_cell_year),
    )


def main() -> None:
    events = load_iscgem(CATALOG)
    print(f'Records in the catalog: {len(events)}')
    cleaned_events, removed = apply_fixed_filters(events)
    for removed_name, count in removed.items():
        print(f'Records removed, {removed_name}: {count}')

    cleaned_events = add_astronomical_year(add_cell_centers(cleaned_events))
    counts = count_test_block(cleaned_events)
    print(
        f'Test block, astronomical years {FIRST_TEST_YEAR}–{LAST_TEST_YEAR}:')
    print(f'  events: {counts.events}')
    print(f'  cells: {counts.cells}')
    print(f'  cell-years: {counts.cell_years}')


if __name__ == '__main__':
    main()
