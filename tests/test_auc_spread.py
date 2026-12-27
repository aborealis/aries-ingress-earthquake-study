"""Tests of planning.auc_spread."""

from math import isclose

from planning.auc_spread import (
    TAIL,
    THRESHOLD,
    chance_ceiling,
    share_above,
    standard_error,
)


def test_standard_error_follows_the_formula_of_the_article() -> None:
    # One pair: the square root of 3 / 12.
    assert standard_error(1) == 0.5

    # A hundred pairs: the square root of 201 / 120000.
    assert isclose(standard_error(100), 0.040927, rel_tol=1e-5)


def test_the_true_auc_itself_is_exceeded_in_half_of_the_experiments() -> None:
    assert share_above(0.58, 0.58, 1000) == 0.5


def test_one_error_from_the_threshold_gives_84_and_16_percent() -> None:
    # The table of the normal distribution: 0.8413 above one standard error and
    # 0.1587 below it.
    error = standard_error(1000)
    above = share_above(THRESHOLD + error, THRESHOLD, 1000)
    below = share_above(THRESHOLD - error, THRESHOLD, 1000)

    assert isclose(above, 0.8413, abs_tol=1e-4)
    assert isclose(below, 0.1587, abs_tol=1e-4)


def test_chance_exceeds_the_chance_ceiling_in_one_case_of_forty() -> None:
    for pairs in (1, 100, 1000, 1666):
        above = share_above(0.5, chance_ceiling(pairs), pairs)

        assert isclose(above, TAIL, abs_tol=1e-9)


def test_the_examples_told_in_the_docstrings() -> None:
    # The examples of standard_error, share_above and chance_ceiling.
    assert isclose(standard_error(1000), 0.0129, abs_tol=5e-5)
    assert isclose(chance_ceiling(1000), 0.525, abs_tol=5e-4)
    assert isclose(share_above(0.58, THRESHOLD, 1000), 0.990, abs_tol=5e-4)

    # The same share for the upper bound of the pairs: the 99.9 % of the first
    # table of article 5.2.1, built for 1,666 pairs.
    assert isclose(share_above(0.58, THRESHOLD, 1666), 0.99865, abs_tol=1e-5)
