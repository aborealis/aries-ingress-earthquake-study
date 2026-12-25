"""Tests of planning.false_alarms."""

import numpy as np
import pytest

from planning.false_alarms import (
    LEVEL,
    auc,
    false_alarms,
    forecast,
    midranks,
    permutation_test,
)
from tests.pairing import YEARS, random_structure


def brute_force_auc(forecasts: np.ndarray, labels: np.ndarray) -> float:
    """The share of the pairs of examples that the positive one wins.

    A tie counts a half.
    """
    positive = forecasts[labels == 1]
    negative = forecasts[labels == 0]
    won = sum((one > negative).sum() + 0.5 * (one == negative).sum()
             for one in positive)
    return float(won / (len(positive) * len(negative)))


def test_midranks_give_equal_values_the_mean_of_their_places() -> None:
    assert midranks(np.array([3.0, 1.0, 2.0, 2.0])).tolist() == [4.0, 1.0, 2.5, 2.5]


def test_auc_equals_the_share_of_the_pairs_that_the_positive_example_wins() -> None:
    generator = np.random.default_rng(11)
    for _ in range(20):
        forecasts = generator.integers(0, 4, size=12).astype(float)
        labels = generator.integers(0, 2, size=12)
        if labels.sum() in (0, len(labels)):
            continue
        ranks = midranks(forecasts)

        assert auc(ranks, labels) == brute_force_auc(forecasts, labels)


def test_the_example_of_the_formula_of_the_auc() -> None:
    # Ranks 1, 2, 3, 4 with the labels 1, 0, 0, 1: the positive one stands
    # above in two of the four pairs.
    ranks = np.array([1.0, 2.0, 3.0, 4.0])
    labels = np.array([1, 0, 0, 1])

    assert auc(ranks, labels) == 0.5


def test_the_examples_told_in_the_docstrings() -> None:
    # The examples of midranks and of auc.
    assert midranks(np.array([10.0, 30.0, 20.0, 30.0])).tolist() == [
        1.0, 3.5, 2.0, 3.5]
    forecasts = np.array([0.9, 0.2, -0.5, 0.4])
    labels = np.array([1, 0, 1, 0])

    ranks = midranks(forecasts)

    assert ranks.tolist() == [4.0, 2.0, 1.0, 3.0]
    assert auc(ranks, labels) == 0.5


def test_the_forecast_follows_the_share_of_the_part_common_to_a_year() -> None:
    years = [2014, 2015, 2016]
    years_of_examples = np.array([2014, 2015, 2014, 2016, 2015])

    common_only = forecast(1.0, years, years_of_examples, np.random.default_rng(5))
    own_only = forecast(0.0, years, years_of_examples, np.random.default_rng(5))

    assert common_only[0] == common_only[2]
    assert own_only[0] != own_only[2]


def test_a_forecast_that_separates_the_classes_is_significant() -> None:
    # Five locations of one pair each: the forecasts of the positive examples
    # are the higher ones, so an exchange of the labels of any location
    # lowers the AUC; only a permutation that exchanges no location reaches
    # the observed AUC.
    forecasts = np.arange(10.0) + 10.0 * ((np.arange(10) + 1) % 2)
    labels = np.array([1, 0] * 5)
    locations = np.repeat(np.arange(5), 2)
    permutations = 200

    exchanges = np.random.default_rng(2).integers(0, 2, size=(permutations, 5))
    unchanged = int((exchanges == 0).all(axis=1).sum())
    generator = np.random.default_rng(2)

    p, _ = permutation_test(
        midranks(forecasts), labels, locations, permutations, generator)

    assert p == (1 + unchanged) / (permutations + 1)
    assert p < 0.025


def test_a_forecast_without_any_link_is_not_significant() -> None:
    # Six locations of one pair each: by chance the AUC is near one half,
    # and the permutations reach it as often as not.
    generator = np.random.default_rng(9)
    forecasts = generator.normal(size=12)
    labels = np.array([1, 0] * 6)
    locations = np.repeat(np.arange(6), 2)

    p, _ = permutation_test(
        midranks(forecasts), labels, locations, 2000, generator)

    assert 0.1 < p < 0.9


def test_the_p_value_counts_the_permutations_that_reach_the_observed_auc() -> None:
    # The AUC of the permutations is computed here one by one.
    forecasts = np.array([5.0, 4.0, 3.0, 1.0, 2.0, 6.0])
    labels = np.array([1, 0, 1, 0, 0, 1])
    locations = np.repeat(np.arange(3), 2)
    ranks = midranks(forecasts)
    permutations = 500
    generator = np.random.default_rng(4)

    p, ceiling = permutation_test(
        ranks, labels, locations, permutations, generator)

    generator = np.random.default_rng(4)
    exchanges = generator.integers(0, 2, size=(permutations, 3))
    permuted = [auc(ranks, labels ^ exchange[locations]) for exchange in exchanges]
    reached = sum(value >= auc(ranks, labels) for value in permuted)
    assert p == (1 + reached) / (permutations + 1)
    # The AUC reached by LEVEL of the permutations is their quantile.
    assert ceiling == pytest.approx(np.quantile(permuted, 1 - LEVEL))


def test_a_forecast_that_reads_the_year_alone_never_rejects_on_chains() -> None:
    # Every year is as often a quiet year as the year of an event, so the AUC
    # of a forecast that depends on the year alone is exactly one half in
    # every experiment: the middle of the permutations, never their tail.
    # With the pairs drawn at random, one event at a time, the years are used
    # unevenly and the test rejects.
    candidates, cells, years_of_events = random_structure(np.random.default_rng(7))
    experiments, permutations = 40, 200

    chains = false_alarms(
        candidates, cells, years_of_events, YEARS, (1.0,), experiments, permutations,
        np.random.default_rng(1), composed_by_chains=True)
    at_random = false_alarms(
        candidates, cells, years_of_events, YEARS, (1.0,), experiments,
        permutations, np.random.default_rng(1), composed_by_chains=False)

    assert chains[0][0] == 0.0
    assert chains[0][1] > 0.5
    assert at_random[0][0] > 0.0
