"""Estimates how many pairs each block of the experiment holds once the
quiet year of an event is chosen.

The quiet year of an event lies in the same block as the event, differs from
its year by at most three years and has no shock within 200 km of the centre
of the cell of the event. A year of a cell is taken in pair by at most one
event of that cell (article 2.2.4).

The pairs are composed by the rule of chains of article 2.2.7, with the
random data of article 2.2.8. So every year is a quiet year exactly as often
as it is the year of an event. Which events stay depends on the random
draws: the rule is repeated several times in each block, and the mean number
of pairs is reported.

The estimate is provisional: declustering (article 2.1.3) is not written
yet, so every event that passed the filters is taken as closing a year, and
the estimate is to be made again on the main shocks.

Usage: python planning/estimate_pairs_after_pairing.py

The catalog file and the number of runs are the constants CATALOG and RUNS.
"""
import math
import sys
from collections import defaultdict
from hashlib import md5
from pathlib import Path

import numpy as np
import pandas as pd
from tqdm import tqdm

# Allow running this script directly (python planning/estimate_pairs_after_pairing.py)
# in addition to the module form (python -m planning.estimate_pairs_after_pairing).
if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from catalog.astronomical_years import add_astronomical_year
from catalog.catalog_loader import load_iscgem
from catalog.deduplication import keep_one_event_per_cell_year
from catalog.distance import EARTH_RADIUS_KM, distance_km
from catalog.filters import apply_fixed_filters
from catalog.geo_grid import add_cell_centers

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CATALOG = PROJECT_ROOT / 'data' / 'isc-gem-cat.csv'

WINDOW_YEARS = 3
RADIUS_KM = 200.0
DEGREES_OF_RADIUS = math.degrees(RADIUS_KM / EARTH_RADIUS_KM)
SEED_NEG = 20250601
RUNS = 100
BLOCKS: tuple[tuple[str, int, int], ...] = (
    ('training block', 1960, 2006),
    ('validation block', 2007, 2012),
    ('full training block', 1960, 2012),
    ('test block', 2014, 2021),
)
Cell = tuple[float, float]


def has_shock_within(
        latitude: float,
        longitude: float,
        points: np.ndarray
) -> bool:
    """True when one of the points stands within RADIUS_KM of the given point."""
    if len(points) == 0:
        return False
    # The box is wider than the circle at every latitude of the circle: one
    # degree of longitude is shorter than one degree of latitude. The
    # longitude is counted along the shorter arc, so that the box crosses
    # the 180th meridian.
    edge = abs(latitude) + DEGREES_OF_RADIUS
    box = DEGREES_OF_RADIUS / math.cos(math.radians(min(edge, 89.9)))
    longitudes = (points[:, 1] - longitude + 180.0) % 360.0 - 180.0
    near = (
        (np.abs(points[:, 0] - latitude) <= DEGREES_OF_RADIUS)
        & (np.abs(longitudes) <= box)
    )
    if not near.any():
        return False
    distances = distance_km(latitude, longitude,
                            points[near, 0], points[near, 1])
    return bool((distances <= RADIUS_KM).any())


def quiet_years(
    latitude: float,
    longitude: float,
    year: int,
    years: range,
    shocks_of_year: dict[int, np.ndarray],
) -> list[int]:
    """The years that can be the quiet year of an event of the given cell.

    (latitude, longitude) is the centre of the cell; years are the
    astronomical years of the block; shocks_of_year holds, for each of them,
    the coordinates of the shocks of that year.
    """
    return [
        other
        for other in years
        if other != year
        and abs(other - year) <= WINDOW_YEARS
        and not has_shock_within(latitude, longitude, shocks_of_year[other])
    ]


def load_events(catalog: Path) -> pd.DataFrame:
    """The events that passed the fixed filters, with their cells and years."""
    events = load_iscgem(catalog)
    passing, _ = apply_fixed_filters(events)
    return add_astronomical_year(add_cell_centers(passing))


def shocks_by_year(
        events: pd.DataFrame,
        years: range
) -> dict[int,          # Year
          np.ndarray]:  # Coordinates of the year's shocks,
    """The coordinates of the shocks of each year as [latitude, longitude] pairs.

    The table events holds the events that make a year of a cell not quiet.
    """
    coordinates = ['latitude', 'longitude']
    return {
        year: events.loc[events['astronomical_year']
                         == year, coordinates].to_numpy()
        for year in years
    }


def candidates_of_block(
    events: pd.DataFrame,
    first_year: int,
    last_year: int,
) -> tuple[list[list[int]],  # Candidates
           list[Cell],       # Cells
           list[int]]:       # Years of events
    """The candidates of a block: the events that can get a quiet year.

    One event per cell and astronomical year of the block is taken. For these
    events the function returns, in the order of the table, the years
    admissible as their quiet year (article 2.2.4), the centres of their
    cells and their years. The table events holds the events that passed the
    fixed filters; every event closes the year in which it happened.
    """
    in_block = events['astronomical_year'].between(first_year, last_year)
    cell_year_events = keep_one_event_per_cell_year(events[in_block])
    years = range(first_year, last_year + 1)
    shocks = shocks_by_year(events, years)
    latitudes = cell_year_events['cell_latitude'].astype(float).tolist()
    longitudes = cell_year_events['cell_longitude'].astype(float).tolist()

    years_of_events = (
        cell_year_events['astronomical_year']
    ).astype(int).tolist()
    candidates = [
        quiet_years(latitude, longitude, year, years, shocks)
        for latitude, longitude, year
        in zip(latitudes, longitudes, years_of_events, strict=True)
    ]
    cells: list[Cell] = list(zip(latitudes, longitudes, strict=True))
    return candidates, cells, years_of_events


def location_id(latitude: float, longitude: float) -> int:
    """The identifier of a cell (loc_id of article 2.2.8).

    It is an integer obtained from the coordinates of the centre of the cell.
    """
    key = f'{round(latitude, 4)},{round(longitude, 4)}'.encode()
    return int.from_bytes(md5(key).digest(), 'big') % (2**32)


def random_data(
    latitude: float,
    longitude: float,
    year: int,
    candidates: list[int],
    run: int,
) -> tuple[float,       # The event's queue number.
           list[int]]:  # Candidate quiet years in their randomized order.
    """The queue number of an event and the order of its candidates (article 2.2.8).

    The generator is seeded by the cell and the year of the event, and in a
    repeated run by the number of the run as well, so that every run has
    other draws.
    """
    seeds = [SEED_NEG + run, location_id(latitude, longitude), year]
    generator = np.random.default_rng(seeds)
    queue_number = float(generator.random())
    order = [int(quiet_year)
             for quiet_year
             in generator.permutation(candidates)]
    return queue_number, order


def free_years(
        years: list[int],
        cell: Cell,
        taken: set[tuple[Cell, int]]
) -> list[int]:
    """The years of the list that nobody took in pair in the cell.

    The set taken holds the pairs of a cell and a year that are taken.
    """
    return [year for year in years if (cell, year) not in taken]


def compose_pairs(
    cells: list[Cell],
    years_of_events: list[int],
    queue_numbers: list[float],
    orders: list[list[int]],
) -> list[int | None]:
    """The quiet year of each event once the pairs of a block are composed.

    The rule of article 2.2.7. The i-th event has the centre of its cell in
    cells[i], its year in years_of_events[i], its number in the queue in
    queue_numbers[i] and its admissible years, in their random order, in
    orders[i]. The i-th place of the result holds the quiet year that the
    event got in pair, or None when the event stayed without one.
    """
    count = len(cells)

    def queue_key(i: int) -> tuple[float, int]:
        return (queue_numbers[i], i)

    events_by_year: dict[int, list[int]] = defaultdict(list)
    for i, year in enumerate(years_of_events):
        events_by_year[year].append(i)

    taken: set[tuple[Cell, int]] = set()
    quiet: list[int | None] = [None] * count
    excluded = [False] * count

    # Point 1: the events start the chains in the order of their queue numbers.
    queue = sorted(range(count), key=queue_key)
    for start in queue:
        if quiet[start] is not None or excluded[start]:
            continue
        # Point 2: the event that starts the chain takes a year in pair.
        start_year = years_of_events[start]
        free = free_years(orders[start], cells[start], taken)
        if not free:
            excluded[start] = True
            continue
        chain = [(start, free[0])]
        taken.add((cells[start], free[0]))
        closed = False
        # Point 4: the chain grows until it closes or dissolves.
        while True:
            # Point 3: the events of the year just taken that can join the chain.
            in_chain = {i for i, _ in chain}
            possible = [(j, free_years(orders[j], cells[j], taken))
                        for j in events_by_year[chain[-1][1]]
                        if quiet[j] is None and not excluded[j] and j not in in_chain]
            possible = [(j, free_j) for j, free_j in possible if free_j]
            if not possible:
                break
            closers = [j for j, free_j in possible if start_year in free_j]
            if closers:
                closer = min(closers, key=queue_key)
                chain.append((closer, start_year))
                closed = True
                break
            possible.sort(key=lambda pair: queue_key(pair[0]))
            following, free_j = possible[0]
            chain.append((following, free_j[0]))
            taken.add((cells[following], free_j[0]))
        if closed:
            for i, year in chain:
                quiet[i] = year
                taken.add((cells[i], year))
        else:
            for i, year in chain:
                taken.discard((cells[i], year))
            excluded[start] = True
    return quiet


def pairs_of_block(
    candidates: list[list[int]],
    cells: list[Cell],
    years_of_events: list[int],
    run: int,
) -> list[int | None]:
    """The quiet year of each event once the pairs of a block are composed in one run.

    The random data of every event are drawn for the run (article 2.2.8) and
    the rule of chains composes the pairs with them. The i-th event has its
    admissible years, in ascending order, in candidates[i], the centre of
    its cell in cells[i] and its year in years_of_events[i].
    """
    data = [random_data(cells[i][0], cells[i][1], years_of_events[i],
                        candidates[i], run) for i in range(len(candidates))]
    return compose_pairs(cells, years_of_events,
                         [number for number, _ in data], [order for _, order in data])


def mean_pairs(
    events: pd.DataFrame,
    first_year: int,
    last_year: int,
    runs: int,
    label: str,
) -> tuple[int, float]:
    """The candidates of a block and the mean number of pairs over the runs.

    The progress bar carries the given label.
    """
    candidates, cells, years_of_events = candidates_of_block(
        events, first_year, last_year)
    kept = 0
    for run in tqdm(range(runs), desc=label):
        quiet = pairs_of_block(candidates, cells, years_of_events, run)
        kept += sum(1 for year in quiet if year is not None)
    return len(candidates), kept / runs


def main() -> None:
    events = load_events(CATALOG)
    print(f'Records that passed the filters: {len(events)}')
    rows: list[tuple[str, int, float]] = []
    for name, first_year, last_year in BLOCKS:
        label = f'{name}, {first_year}–{last_year}'
        rows.append(
            (label,)
            + mean_pairs(events, first_year, last_year, RUNS, label)
        )

    print()
    print(f'Pairs expected in each block, the mean over {RUNS} runs, '
          'before declustering:')
    print('Block'.ljust(36) + 'Candidates'.rjust(12) + 'Expected pairs'.rjust(16))
    for label, candidates, mean in rows:
        print(label.ljust(36) + f'{candidates:>12}' + f'{mean:>16.0f}')


if __name__ == '__main__':
    main()
