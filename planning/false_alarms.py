"""Estimates how often the permutation test gives a false alarm when the pairs of
the test block are composed one event at a time, without balance (article 2.2.5),
and when they are composed by the rule of chains (article 4.1.1).

The forecast of the model for a chart is the sum of two parts: one common to
all charts of its year and one random part of its own. The share of the common
part in the spread of the forecast is given: 1 means that the forecast depends
on the year alone, 0 that it does not depend on the year at all.

There is no astrological link in the estimate, so every rejection of the test
is false. The test is the permutation test by locations of article 4.1.1: the
AUC of the forecasts is compared with the AUC obtained when the labels of all
the pairs of a location are exchanged together, in a number of permutations.
The test rejects when the share of the permutations that reach the observed
AUC, with the correction of one, is below LEVEL. LEVEL is the level of 2.5 %
of article 5.1, which follows from the correction of Bonferroni for two models.

Two tables are made. In the first the pairs are drawn at random, one event at
a time, as in uneven_use_of_years, EXPERIMENTS times for each share. In the
second they are composed by the rule of chains of article 2.2.7 in
CHAIN_EXPERIMENTS experiments; one composition serves all the shares, since
it does not depend on them. The second table also gives the AUC reached by
LEVEL of the permutations: the test rejects from about that AUC on.

The estimate is provisional in the same way as the uneven use of years:
every event that passed the filters is taken as closing a year.

Usage: python planning/false_alarms.py

The catalog file is the constant CATALOG of helpers/experiment.py; the
numbers of experiments and permutations are the constants EXPERIMENTS,
CHAIN_EXPERIMENTS and PERMUTATIONS.
"""

import sys
from pathlib import Path

import numpy as np
from tqdm import tqdm

# Allow running this script directly (python planning/false_alarms.py)
# in addition to the module form (python -m planning.false_alarms).
if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from helpers.type_annotations import (
    Candidates,
    Cells,
    YearsOfBlock,
    YearsOfEvents,
)
from planning.estimate_pairs_after_pairing import pairs_of_block
from planning.uneven_use_of_years import (
    FIRST_YEAR,
    LAST_YEAR,
    SEED,
    candidates_of_test_block,
    draw_pairs_at_random,
)

LEVEL = 0.025
SHARES: tuple[float, ...] = (0.01, 0.03, 0.05, 0.1, 0.2, 0.35, 0.5, 1.0)
EXPERIMENTS = 1000
CHAIN_EXPERIMENTS = 4000
PERMUTATIONS = 1000


def forecast(
    share: float,
    years: YearsOfBlock,
    years_of_examples: np.ndarray,
    generator: np.random.Generator,
) -> np.ndarray:  # one forecast per example, in the order of years_of_examples
    """The forecast of the model for each example.

    Each forecast is one random number, without a lower or an upper bound:
    0 on the average, with a standard deviation of 1, so that about two
    thirds of the forecasts lie between -1 and 1 and 95 % between -2 and 2.
    As in the experiment, the larger the number, the more the model expects
    an earthquake for the chart.

    The part common to a year is a random value per year, the part proper to
    the chart a random value per example; their shares in the spread of the
    forecast are share and 1 - share. The argument years lists the years of
    the block, and years_of_examples - the year of each example.
    """
    common = generator.normal(size=len(years))
    own = generator.normal(size=len(years_of_examples))
    position = {year: k for k, year in enumerate(years)}
    return (
        # The part common to all the examples of a year: the random value of their year.
        share ** 0.5 * common[[position[year] for year in years_of_examples]]
        # The part proper to the example itself.
        + (1 - share) ** 0.5 * own
    )


def midranks(values: np.ndarray) -> np.ndarray:
    """The rank of each value from the smallest one.

    A rank is the place of a value among all the values put in order: the
    smallest value gets the rank 1, the next one 2, and so on up to
    len(values) for the largest. The ranks are used because the AUC depends
    only on the order of the forecasts, not on their size; so the forecasts
    are replaced by their ranks before the AUC is computed.

    The list values holds the forecasts of all the examples of one
    experiment, the charts of the event years and of their quiet years
    together. Every value gets its rank back at its own place in the list.

    Equal values share the mean of their ranks: two equal values that would
    take the ranks 3 and 4 both get 3.5.

    For example, [10, 30, 20, 30]. Put in order, the values are 10, 20, 30,
    30 and take the ranks 1, 2, 3, 4; the two equal values take the mean of
    the ranks 3 and 4, that is 3.5. Back in their places, the ranks are
    [1, 3.5, 2, 3.5].
    """
    order = np.argsort(  # positions from the smallest value
        values,
        kind='stable'
    )
    # The distinct values, the group of each value and the size of each group.
    (
        _,
        inverse,
        counts
    ) = np.unique(
        values[order],
        return_inverse=True,
        return_counts=True
    )
    ends = np.cumsum(counts)  # the last rank of each group
    # the mean of its first and last rank
    mean_rank = (ends - counts + ends + 1) / 2
    ranks = np.empty(len(values))
    # each value gets its group's rank
    ranks[order] = mean_rank[inverse]
    return ranks


def auc(ranks: np.ndarray, labels: np.ndarray) -> float:
    """The area under the ROC curve of the ranks for the given labels.

    A label of 1 marks a positive example (the chart of an event year) and a
    label of 0 a negative one (the chart of a quiet year). The AUC is the
    share of the pairs of a positive and a negative example in which the
    positive one has the larger rank.

    For example, four examples with the forecasts 0.9, 0.2, -0.5, 0.4 and
    the labels 1, 0, 1, 0. The ranks are 4, 2, 1, 3. Of the four pairs of a
    positive and a negative example, (0.9, 0.2) and (0.9, 0.4) are won by the
    positive one and (-0.5, 0.2), (-0.5, 0.4) are lost: the AUC is 2 / 4 =
    0.5.

    How the formula is built is told in auc_from_rank_sums, which does the
    arithmetic.
    """
    positives = int(labels.sum())
    negatives = len(labels) - positives
    return float(auc_from_rank_sums(ranks @ labels, positives, negatives))


def auc_from_rank_sums(
    sums_of_ranks: np.ndarray,
    positives: int,
    negatives: int,
) -> np.ndarray:
    """The AUC for given sums of the ranks of the positive examples.

    How the formula is built. Counted among themselves, the positive
    examples take the ranks 1, 2, ..., positives, whose sum is
    positives * (positives + 1) / 2. Every negative example that stands
    below a positive one raises the rank of that positive example by one.
    So the sum of the ranks of the positive examples minus the first number
    counts the pairs of a positive and a negative example in which the
    negative one stands below the positive one. The AUC is the share of all
    such pairs, positives * negatives in number. A positive and a negative
    example of equal value share their ranks, and such a pair counts half.

    For example, the ranks 1, 2, 3, 4 with the labels 1, 0, 0, 1 give the
    sum 1 + 4 = 5 for 2 positives and 2 negatives, and (5 - 2 * 3 / 2) /
    (2 * 2) = 0.5: in two of the four pairs the positive one stands above.

    The array sums_of_ranks holds one sum, or one sum for each of several labellings.
    """
    return (sums_of_ranks - positives * (positives + 1) / 2) / (positives * negatives)


def permutation_test(
    ranks: np.ndarray,
    labels: np.ndarray,
    locations: np.ndarray,
    permutations: int,
    generator: np.random.Generator,
) -> tuple[
    float,  # the p-value: the share of the permutations that reach the observed AUC
    float   # the AUC reached by LEVEL of the permutations
]:
    """The p-value of the test by locations and the AUC from which it rejects.

    In each permutation the labels of all the examples of a location are
    exchanged together. The array locations gives the location of each
    example as a number from 0 on.

    The AUC reached by LEVEL of the permutations is their quantile of the
    order 1 - LEVEL: about LEVEL of the permutations have an AUC this high
    or higher. The observed AUC must stand above it for the p-value to fall
    below LEVEL.
    """
    observed = auc(ranks, labels)
    positives = int(labels.sum())
    negatives = len(labels) - positives
    exchanges = generator.integers(
        0, 2,
        size=(permutations, int(locations.max()) + 1)
    )
    exchanged_labels = labels ^ exchanges[:, locations]
    # With the ranks fixed, the AUC is linear in the labels, so the AUC of
    # all the permutations is one product of a matrix by a vector.
    exchanged = auc_from_rank_sums(
        exchanged_labels @ ranks, positives, negatives)
    reached = int(np.count_nonzero(exchanged >= observed))
    return ((reached + 1) / (permutations + 1),
            float(np.quantile(exchanged, 1 - LEVEL)))


def false_alarms(

    candidates: Candidates,
    cells: Cells,
    years_of_events: YearsOfEvents,
    years: YearsOfBlock,
    shares: tuple[float, ...],
    experiments: int,
    permutations: int,
    generator: np.random.Generator,
    composed_by_chains: bool,
) -> list[tuple[
    float,  # the share of the experiments in which the test rejects without a link
    float   # the mean AUC, over the experiments, that LEVEL of the permutations reach
]]:
    """The false alarms of the test for each share of the part common to a year.

    The arguments candidates, cells and years_of_events describe the events of
    the block as in estimate_pairs_after_pairing. One experiment is one
    composition of the pairs and, for each share, a forecast of the model and
    its test; the list returned stands in the order of shares. The progress
    bar shows the experiments.

    The pairs are composed in one of two ways. With composed_by_chains they
    follow the rule of chains of article 2.2.7, and the number of the
    experiment is the run of the random data (article 2.2.8). Otherwise every
    event takes a free year at random, one event at a time, as in
    uneven_use_of_years: the pairs stand without balance by years, as in
    article 2.2.5.
    """
    code = {cell: k for k, cell in enumerate(sorted(set(cells)))}
    location_of = np.array([code[cell] for cell in cells])
    label = ('pairs composed by chains' if composed_by_chains
             else f'common part {shares[0]:.2f}')
    alarms = [0 for _ in shares]
    ceilings = [0.0 for _ in shares]
    for experiment in tqdm(range(experiments), desc=label):
        if composed_by_chains:
            quiet = pairs_of_block(
                candidates, cells, years_of_events, experiment)
        else:
            quiet = draw_pairs_at_random(
                candidates, cells, years_of_events, generator)
        # The pairs that were composed: each event with the quiet year it got.
        pairs = [(k, year) for k, year in enumerate(quiet) if year is not None]
        events = [k for k, _ in pairs]
        quiet_years = [year for _, year in pairs]
        # The labels as in the experiment: the year of the event is positive,
        # its quiet year negative.
        locations = np.concatenate([location_of[events], location_of[events]])
        labels = np.concatenate([
            np.ones(len(pairs), dtype=np.int64),
            np.zeros(len(pairs), dtype=np.int64)
        ])
        years_of_examples = np.array(
            [years_of_events[k] for k in events]
            + quiet_years, dtype=np.int64
        )
        for place, share in enumerate(shares):
            ranks = midranks(forecast(share, years, years_of_examples, generator))
            p_value, ceiling = permutation_test(
                ranks, labels, locations, permutations, generator)
            alarms[place] += p_value < LEVEL
            ceilings[place] += ceiling
    return [(alarm / experiments, ceiling / experiments)
            for alarm, ceiling in zip(alarms, ceilings, strict=True)]


def main() -> None:
    candidates, cells, years_of_events = candidates_of_test_block()
    years = list(range(FIRST_YEAR, LAST_YEAR + 1))

    # The first table is made as when it was first published: one share at a
    # time, with a new generator for each.
    rates: list[float] = []
    for share in SHARES:
        generator = np.random.default_rng(SEED)
        # One share was asked for, so one result came back.
        (rate, _), = false_alarms(
            candidates, cells, years_of_events, years, (share,),
            EXPERIMENTS, PERMUTATIONS, generator, composed_by_chains=False)
        rates.append(rate)

    print()
    print(f'False alarms of the permutation test in {EXPERIMENTS} experiments, '
          f'{PERMUTATIONS} permutations each; the norm is {100 * LEVEL:.1f} %:')
    print('Part of the forecast common to all charts of a year   False alarms')
    for share, rate in zip(SHARES, rates, strict=True):
        print(f'{100 * share:>51.0f} %  {100 * rate:>12.1f} %')

    generator = np.random.default_rng(SEED)
    chains = false_alarms(
        candidates, cells, years_of_events, years, SHARES,
        CHAIN_EXPERIMENTS, PERMUTATIONS, generator, composed_by_chains=True)

    print()
    print(f'The pairs composed by the rule of chains: false alarms in '
          f'{CHAIN_EXPERIMENTS} experiments, {PERMUTATIONS} permutations each; '
          f'the norm is {100 * LEVEL:.1f} %:')
    print('Part of the forecast common to all charts of a year   False alarms   '
          f'AUC reached by {100 * LEVEL:.1f} % of the permutations')
    for share, (rate, ceiling) in zip(SHARES, chains, strict=True):
        print(f'{100 * share:>51.0f} %  {100 * rate:>12.1f} %   {ceiling:>8.3f}')


if __name__ == '__main__':
    main()
