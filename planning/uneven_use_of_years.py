"""Counts how often each year of the test block is used as the year of an event and
as the quiet year when the quiet year of every event is drawn at random, one event
at a time (article 2.2.5).

The events are taken year by year, the cells in a random order. An event takes at
random one of its admissible quiet years that is still free in its cell; an event
without such a year stays without a pair. A year of a cell is taken by at most one
event of that cell.

Which years are taken depends on the draws, so the rule is repeated many times, and
the mean count of each year is reported.

Declustering (article 2.1.3) is not written yet, so every event that passed the filters
is taken as closing a year.

Usage: python planning/uneven_use_of_years.py

The catalog file is the constant CATALOG of estimate_pairs_after_pairing; the
number of runs is the constant RUNS.
"""

import sys
from pathlib import Path

import numpy as np
from tqdm import tqdm

# Allow running this script directly (python planning/uneven_use_of_years.py)
# in addition to the module form (python -m planning.uneven_use_of_years).
if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from planning.estimate_pairs_after_pairing import (
    CATALOG,
    Cell,
    candidates_of_block,
    free_years,
    load_events,
)

FIRST_YEAR, LAST_YEAR = 2014, 2021
SEED = 2026
RUNS = 300


def draw_pairs_at_random(
    candidates: list[list[int]],
    cells: list[Cell],
    years_of_events: list[int],
    generator: np.random.Generator,
) -> list[int | None]:
    """The quiet year of each event when every event takes a free year at random.

    The events are taken year by year, the cells in a random order. An event
    takes at random one of its admissible quiet years that is still free in
    its cell; an event without such a year stays without a pair.

    The i-th event has its admissible quiet years in candidates[i], the
    centre of its cell in cells[i] and its year in years_of_events[i]. The
    i-th place of the result holds the quiet year that the event got in pair,
    or None when the event stayed without one.
    """
    count = len(candidates)
    keys = [generator.random() for _ in range(count)]
    order = sorted(range(count), key=lambda i: (
        years_of_events[i], keys[i], i))
    taken: set[tuple[Cell, int]] = set()
    quiet: list[int | None] = [None] * count
    for i in order:
        free = free_years(candidates[i], cells[i], taken)
        if not free:
            continue
        year = int(generator.choice(free))
        quiet[i] = year
        taken.add((cells[i], year))
    return quiet


def candidates_of_test_block() -> tuple[
    list[list[int]],    # admissible years for each event
    list[Cell],         # cell for each event
    list[int]           # astronomical year for each event
]:
    """The candidates of the test block, read from the catalog.

    The counts of the block are printed.
    """
    candidates, cells, years_of_events = candidates_of_block(
        load_events(CATALOG), FIRST_YEAR, LAST_YEAR)
    without = sum(1 for admissible in candidates if not admissible)
    print(f'Test block, astronomical years {FIRST_YEAR}–{LAST_YEAR}: '
          f'{len(candidates)} events after deduplication, '
          f'{without} of them without a quiet year.')
    return candidates, cells, years_of_events


def mean_use_by_year(
    candidates: list[list[int]],
    cells: list[Cell],
    years_of_events: list[int],
    runs: int,
) -> tuple[
    np.ndarray,  # mean event-year counts, indexed from FIRST_YEAR
    np.ndarray   # mean quiet-year counts, indexed from FIRST_YEAR
]:
    """How often each year of the test block is used, on the average over the runs.

    The arguments candidates, cells and years_of_events describe the events
    of the block as in estimate_pairs_after_pairing. Returns, for each year
    of the block, the mean number of pairs in which it is the year of the
    event and the mean number in which it is the quiet year. The progress
    bar is shown.
    """
    years = list(range(FIRST_YEAR, LAST_YEAR + 1))
    generator = np.random.default_rng(SEED)
    as_event = np.zeros(len(years))
    as_quiet = np.zeros(len(years))

    for _ in tqdm(range(runs), desc='random draws'):
        quiet = draw_pairs_at_random(
            candidates, cells, years_of_events, generator)
        for year, quiet_year in zip(years_of_events, quiet, strict=True):
            if quiet_year is not None:
                as_event[year - FIRST_YEAR] += 1
                as_quiet[quiet_year - FIRST_YEAR] += 1
    return as_event / runs, as_quiet / runs


def main() -> None:
    candidates, cells, years_of_events = candidates_of_test_block()
    as_event, as_quiet = mean_use_by_year(
        candidates, cells, years_of_events, RUNS)

    print()
    print(f'The mean number of times each year is used, over {RUNS} runs, '
          'before declustering:')
    years = range(FIRST_YEAR, LAST_YEAR + 1)
    print(' ' * 22 + ''.join(f'{year:>8}' for year in years) + f'{"total":>8}')
    print('Positive examples'.ljust(22)
          + ''.join(f'{value:8.0f}' for value in as_event) + f'{as_event.sum():8.0f}')
    print('Negative examples'.ljust(22)
          + ''.join(f'{value:8.0f}' for value in as_quiet) + f'{as_quiet.sum():8.0f}')


if __name__ == '__main__':
    main()
