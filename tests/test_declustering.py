"""Tests of catalog_data.declustering.declustering."""

import math

import numpy as np
import pandas as pd
import pytest

from catalog_data.declustering.declustering import (
    Mixture,
    b_value,
    crossing_between_domes,
    edge_effect_count,
    fit_mixture,
    is_main_shock,
    proximity,
)
from catalog_data.helpers.distance import EARTH_RADIUS_KM
from helpers.astronomical_years import spring_ingress
from tests.events import make_events

ONE_DEGREE_KM = 2 * math.pi * EARTH_RADIUS_KM / 360
"""The distance of two points one degree apart on the equator."""


def test_b_value_is_log10_of_e_over_the_mean_above_the_threshold() -> None:
    # The mean of 5.5 and 6.5 is 6.0, half a unit above the threshold 5.5.
    expected = 2 * math.log10(math.e)
    assert b_value(np.array([5.5, 6.5])) == pytest.approx(expected)


def test_nearest_earlier_event_is_found_by_proximity_not_by_time() -> None:
    # Three events on the equator: the third one is 0.05° from the first
    # and 0.95° from the second.
    events = make_events(
        (1, '2010-01-01 12:00', 0.0, 0.00, 10.0, 8.0),
        (2, '2010-06-01 12:00', 0.0, 1.00, 10.0, 5.5),
        (3, '2010-06-02 12:00', 0.0, 0.05, 10.0, 5.5),
    )
    degree = ONE_DEGREE_KM
    # The way of the third event to the first one: 152 days, 0.05°, the
    # magnitude of the first one.
    to_first = (152 / 365.25) * (0.05 * degree) ** 1.6 * 10 ** -8.0
    # The way to the second one: one day, 0.95°, magnitude 5.5. It is
    # longer, although the second event is the day before.
    to_second = (1 / 365.25) * (0.95 * degree) ** 1.6 * 10 ** -5.5
    assert to_second > 100 * to_first

    values = proximity(events, 1.0)

    assert np.isnan(values[0])
    way_of_second = (151 / 365.25) * degree ** 1.6 * 10 ** -8.0
    assert values[1] == pytest.approx(way_of_second, rel=1e-9)
    assert values[2] == pytest.approx(to_first, rel=1e-9)


def test_fit_mixture_finds_two_well_separated_components() -> None:
    generator = np.random.default_rng(0)
    sample = np.concatenate([
        generator.normal(-7.0, 0.5, 300),
        generator.normal(-4.5, 0.7, 700),
    ])
    generator.shuffle(sample)

    mixture = fit_mixture(sample)

    by_dome = sorted(zip(mixture.mean, mixture.share, strict=True))
    assert by_dome[0][0] == pytest.approx(-7.0, abs=0.1)
    assert by_dome[1][0] == pytest.approx(-4.5, abs=0.1)
    assert by_dome[0][1] == pytest.approx(0.3, abs=0.05)
    assert by_dome[1][1] == pytest.approx(0.7, abs=0.05)
    assert sum(mixture.share) == pytest.approx(1.0)


def test_crossing_of_equal_components_is_halfway_between_their_domes() -> None:
    mixture = Mixture(share=(0.5, 0.5), mean=(-7.0, -4.5), spread=(1.0, 1.0))
    assert crossing_between_domes(mixture) == pytest.approx(-5.75)


def test_second_crossing_outside_the_domes_is_not_the_threshold() -> None:
    # The weighted densities cross at -5.418 and at -0.582.
    mixture = Mixture(share=(0.5, 0.5), mean=(-7.0, -4.0), spread=(2.0, 1.0))
    assert crossing_between_domes(mixture) == pytest.approx(-5.418, abs=1e-3)


def test_components_that_do_not_cross_give_no_threshold() -> None:
    mixture = Mixture(share=(0.99, 0.01), mean=(-7.0, -4.0), spread=(2.0, 1.0))
    assert crossing_between_domes(mixture) is None


def test_events_below_the_threshold_are_aftershocks() -> None:
    log_proximity = np.array([np.nan, -7.0, -6.0, -5.0])

    found = is_main_shock(log_proximity, -6.0)

    assert found.tolist() == [True, False, True, True]


def test_without_a_threshold_every_event_is_a_main_shock() -> None:
    log_proximity = np.array([np.nan, -7.0, -6.0, -5.0])

    found = is_main_shock(log_proximity, None)

    assert found.tolist() == [True, True, True, True]


def test_edge_effect_counts_main_shocks_near_the_events_before() -> None:
    # A degree of latitude is about 111 km, half a degree about 56 km.
    start = spring_ingress(2007)
    day = pd.Timedelta(days=1)

    def at(days: float) -> str:
        """The moment the given number of days after the start of 2007."""
        return (start + days * day).strftime('%Y-%m-%d %H:%M:%S')

    main_shocks = make_events(
        # Ten days into the block, near the event of the block before.
        (1, at(10), 0.0, 0.0, 10.0, 5.6),
        # Within the first 90 days, but far from every earlier event.
        (2, at(89), 0.0, 10.0, 10.0, 5.5),
        # Near an earlier event, but after the first 90 days.
        (3, at(91), 0.0, 20.0, 10.0, 5.5),
    )
    events_before = make_events(
        # Ten days before the block: within its last 90 days.
        (4, at(-10), 0.5, 0.0, 10.0, 7.5),
        # Near the third main shock, but more than 90 days before the block.
        (5, at(-100), 0.0, 20.0, 10.0, 6.0),
        # Within the last 90 days, but far from the first main shock.
        (6, at(-5), 5.0, 0.0, 10.0, 5.5),
    )

    assert edge_effect_count(main_shocks, events_before, 2007) == 1
