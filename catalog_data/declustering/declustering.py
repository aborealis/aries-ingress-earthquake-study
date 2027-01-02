"""Declustering of the catalog (article, section 2.1.3).

The method of Zaliapin and Ben-Zion compares every event of a block of
years with the events of the same block that precede it in time. The
proximity of an event to an earlier one is

    t * r ** d * 10 ** (-b * m),

where t is the time between the two events in years, r the distance
between their epicentres in kilometres and m the magnitude of the earlier
event. The smallest proximity over the earlier events belongs to the event
itself. Its values fall into two clusters, and the threshold between them
separates the aftershocks (a small proximity) from the main shocks.

Unlike the fixed filters, the declustering uses quantities estimated from
the data: b and the threshold. They are estimated on a training block and
applied to that block and to the block that follows it.

Run as a script, the module counts what the declustering of article 2.1.3
leaves in each block: the training block 1960–2006 serves the validation
block 2007–2012, and the full training block 1960–2012 serves the test
block 2014–2021. For each block it prints the number of aftershocks and of
main shocks, and how many main shocks stay once there is one per cell and
year (article 2.1.4).

Usage: python catalog_data/declustering/declustering.py

The catalog file and the blocks of years are the constants CATALOG and
BLOCKS of helpers/experiment.py.
"""

import math
import sys
from pathlib import Path
from typing import NamedTuple

import numpy as np
import numpy.typing as npt
import pandas as pd
from sklearn.mixture import GaussianMixture
from tqdm import tqdm

# Allow running this file directly
# (python catalog_data/declustering/declustering.py) in addition to
# the module form (python -m catalog_data.declustering.declustering).
if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from catalog_data.deduplication.deduplication import (
    keep_one_event_per_cell_year,
)
from catalog_data.filtering.filters import MIN_MAGNITUDE, apply_fixed_filters
from catalog_data.helpers.distance import distance_km
from catalog_data.raw_data.catalog_loader import load_iscgem
from helpers.astronomical_years import add_astronomical_year, spring_ingress
from helpers.experiment import BLOCKS, CATALOG
from helpers.geo_grid import add_cell_centers
from helpers.type_annotations import Events, EventsWithYear

FRACTAL_DIMENSION = 1.6
DAYS_PER_YEAR = 365.25
ROWS_AT_A_TIME = 128
N_STARTS = 20
SEED = 2026
TOLERANCE = 1e-8
MAX_ITERATIONS = 3000
EDGE_DAYS = 90
EDGE_RADIUS_KM = 100.0


class Mixture(NamedTuple):
    """A mixture of two log-normal distributions fitted to proximity values."""

    share: tuple[float, float]
    """The weights of the two components; they sum to 1."""

    mean: tuple[float, float]
    """The means of the components in log10 of the proximity: the places of
    the two domes."""

    spread: tuple[float, float]
    """The standard deviations of the components in log10 of the proximity."""


def b_value(magnitudes: npt.NDArray[np.float64]) -> float:
    """The estimate of the parameter b of article 2.1.3.

    It is the maximum likelihood estimate for the magnitudes of a training
    block above the lower threshold MIN_MAGNITUDE of the catalog:
    log10(e) divided by the difference between their mean and the threshold.
    """
    return math.log10(math.e) / (float(np.mean(magnitudes)) - MIN_MAGNITUDE)


def proximity(events: Events, b: float) -> npt.NDArray[np.float64]:
    """The proximity of each event to the nearest event before it.

    The table holds the events of one block in the order of time. For the
    event at a place, every event at an earlier place is compared with it,
    and the smallest proximity is returned at that place. The first event
    has no event before it: its proximity is nan.
    """
    count = len(events)
    # The time in years counted from the first event.
    time = (
        (events['time'] - events['time'].iloc[0])
        / pd.Timedelta(days=DAYS_PER_YEAR)
    )
    time = time.to_numpy(dtype=float)
    latitude = events['latitude'].to_numpy(dtype=float)
    longitude = events['longitude'].to_numpy(dtype=float)
    magnitude = events['magnitude'].to_numpy(dtype=float)
    place = np.arange(count)
    result = np.empty(count)
    for first in tqdm(range(0, count, ROWS_AT_A_TIME),
                      desc='proximity',
                      leave=False):
        last = min(first + ROWS_AT_A_TIME, count)
        later = np.arange(first, last)
        distance = distance_km(
            latitude[later, None],
            longitude[later, None],
            latitude, longitude
        )
        value = (time[later, None] - time) * distance ** FRACTAL_DIMENSION
        value = value * 10.0 ** (-b * magnitude)
        # The events at the place of an event and after it are not before it.
        value[later[:, None] <= place] = np.inf
        result[later] = value.min(axis=1)
    result[0] = np.nan
    return result


def fit_mixture(log_proximity: npt.NDArray[np.float64]) -> Mixture:
    """The mixture of two log-normal distributions fitted to the values.

    A log-normal distribution of the proximity is a normal distribution of
    its log10, so the mixture is fitted to log_proximity by the expectation
    maximization of scikit-learn. The fit starts N_STARTS times from k-means
    and the start with the largest likelihood is kept.
    """
    fitted = GaussianMixture(
        n_components=2,
        tol=TOLERANCE,
        max_iter=MAX_ITERATIONS,
        n_init=N_STARTS,
        random_state=SEED,
    ).fit(log_proximity[:, None])
    share = np.asarray(fitted.weights_, dtype=float)
    mean = np.asarray(fitted.means_, dtype=float)[:, 0]
    spread = np.sqrt(np.asarray(fitted.covariances_, dtype=float)[:, 0, 0])
    return Mixture(
        share=(float(share[0]), float(share[1])),
        mean=(float(mean[0]), float(mean[1])),
        spread=(float(spread[0]), float(spread[1])),
    )


def crossing_between_domes(mixture: Mixture) -> float | None:
    """The threshold of article 2.1.3 in log10 of the proximity, or None.

    The threshold is the value where the weighted densities of the two
    components are equal and that lies between their means. The equality is
    a quadratic equation, so the weighted densities cross at most twice;
    the crossing outside the means is not the threshold. When there is no
    crossing between the means, the mixture gives no threshold.
    """
    (share_1, share_2), (mean_1, mean_2), (spread_1, spread_2) = mixture
    quadratic = (spread_2 ** -2 - spread_1 ** -2) / 2
    linear = mean_1 / spread_1 ** 2 - mean_2 / spread_2 ** 2
    constant = (math.log(share_1 / share_2) + math.log(spread_2 / spread_1)
                + mean_2 ** 2 / (2 * spread_2 ** 2)
                - mean_1 ** 2 / (2 * spread_1 ** 2))
    if abs(quadratic) < 1e-12:
        crossings = [-constant / linear]
    else:
        discriminant = linear ** 2 - 4 * quadratic * constant
        if discriminant < 0:
            return None
        root = math.sqrt(discriminant)
        crossings = [(-linear - root) / (2 * quadratic),
                     (-linear + root) / (2 * quadratic)]
    between = [value for value in crossings
               if min(mean_1, mean_2) < value < max(mean_1, mean_2)]
    return between[0] if between else None


def is_main_shock(
    log_proximity: npt.NDArray[np.float64],
    threshold: float | None,
) -> npt.NDArray[np.bool_]:
    """True for each event that article 2.1.3 calls a main shock.

    log_proximity holds, in log10, what proximity returns for a block, and
    threshold is the crossing between the domes of the mixture of the
    training block. An event with a proximity below the threshold is an
    aftershock; the event without an event before it and an event with a
    proximity equal to the threshold are main shocks. Without a threshold
    every event is a main shock.
    """
    if threshold is None:
        return np.ones(len(log_proximity), dtype=bool)
    main_shock = log_proximity >= threshold
    main_shock[0] = True
    return main_shock


def edge_effect_count(
    main_shocks: Events,
    events_before: Events,
    first_year: int,
) -> int:
    """The diagnostic counter of the edge effect of article 2.1.3.

    main_shocks holds the main shocks of a block and events_before the
    events of the block before it, main shocks and aftershocks alike. The
    block begins at the spring ingress of first_year. The function returns
    how many main shocks of its first EDGE_DAYS stand within EDGE_RADIUS_KM
    of an event of the last EDGE_DAYS of the block before it: they may be
    aftershocks that found no event to belong to in their own block.
    """
    start = spring_ingress(first_year)
    edge = pd.Timedelta(days=EDGE_DAYS)
    first_days = main_shocks[main_shocks['time'] < start + edge]
    last_days = events_before[events_before['time'] >= start - edge]
    distance = distance_km(
        first_days['latitude'].to_numpy(dtype=float)[:, None],
        first_days['longitude'].to_numpy(dtype=float)[:, None],
        last_days['latitude'].to_numpy(dtype=float),
        last_days['longitude'].to_numpy(dtype=float),
    )
    return int((distance <= EDGE_RADIUS_KM).any(axis=1).sum())


def events_of_block(
    events: EventsWithYear, first_year: int, last_year: int
) -> EventsWithYear:
    """The events of a block of astronomical years, in the order of time."""
    in_block = events['astronomical_year'].between(first_year, last_year)
    return events[in_block]


def describe(
    name: str, events: EventsWithYear, main_shocks: EventsWithYear
) -> None:
    """Prints what the declustering leaves of a block."""
    located = add_cell_centers(main_shocks)
    one_per_cell_year = keep_one_event_per_cell_year(located)
    aftershocks = len(events) - len(main_shocks)
    print(f'  {name}: events {len(events)}, aftershocks {aftershocks}, '
          f'main shocks {len(main_shocks)}, '
          f'one per cell and year {len(one_per_cell_year)}')


def main() -> None:
    passing, _ = apply_fixed_filters(load_iscgem(CATALOG))
    events = add_astronomical_year(passing).sort_values('time', kind='stable')
    training, validation, full_training, test = BLOCKS
    phases = ((training, validation), (full_training, test))

    for estimated_on, followed_by in phases:
        name, first_year, last_year = estimated_on
        trained = events_of_block(events, first_year, last_year)
        magnitudes = trained['magnitude'].to_numpy(dtype=float)
        b = b_value(magnitudes)
        values: npt.NDArray[np.float64] = np.log10(proximity(trained, b))
        mixture = fit_mixture(values[1:])
        threshold = crossing_between_domes(mixture)

        print(f'Parameters estimated on the {name}, '
              f'{first_year}–{last_year}:')
        print(f'  events {len(trained)}; mean magnitude '
              f'{magnitudes.mean():.4f}; b {b:.4f}')
        domes = sorted(zip(mixture.mean, mixture.spread, mixture.share,
                           strict=True))
        for mean, spread, share in domes:
            print(f'  component: share {share:.3f}, mean {mean:.2f}, '
                  f'spread {spread:.2f}, in log10 of the proximity')
        if threshold is None:
            print('  the mixture gives no threshold: '
                  'every event is a main shock')
        else:
            print(f'  threshold {threshold:.3f} in log10 of the proximity, '
                  f'the proximity {10 ** threshold:.2e}')

        main_shocks = trained[is_main_shock(values, threshold)]
        describe(f'{name}, {first_year}–{last_year}', trained, main_shocks)

        next_name, next_first, next_last = followed_by
        following = events_of_block(events, next_first, next_last)
        values = np.log10(proximity(following, b))
        main_shocks = following[is_main_shock(values, threshold)]
        describe(f'{next_name}, {next_first}–{next_last}', following,
                 main_shocks)
        counter = edge_effect_count(main_shocks, trained, next_first)
        print(f'  edge effect: {counter} of these main shocks lie within '
              '100 km of an event of the last 90 days of the block before')


if __name__ == '__main__':
    main()
