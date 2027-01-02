"""Tests of planning.uneven_use_of_years."""

import numpy as np

from helpers.type_annotations import Candidates
from planning.uneven_use_of_years import draw_pairs_at_random
from tests.cells import CELL_A, CELL_B, CELLS


def test_every_event_gets_a_free_year() -> None:
    years_of_events = [2015, 2016, 2016, 2015]
    candidates = [[2016, 2017], [2015, 2017], [2017, 2015], [2016, 2017]]

    quiet = draw_pairs_at_random(candidates, CELLS, years_of_events,
                                 np.random.default_rng(3))

    assert all(quiet[i] in candidates[i] for i in range(len(quiet)))
    assert len(set(zip(CELLS, quiet, strict=True))) == len(quiet)


def test_an_event_whose_year_is_taken_stays_without_a_pair() -> None:
    # Two events of one cell want the same year; a third has no candidate.
    years_of_events = [2015, 2017, 2016]
    candidates: Candidates = [[2016], [2016], []]

    for seed in range(5):
        quiet = draw_pairs_at_random(
            candidates, [CELL_A, CELL_A, CELL_B],
            years_of_events, np.random.default_rng(seed)
        )

        assert quiet == [2016, None, None]
