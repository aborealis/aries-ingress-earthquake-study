"""Tests of planning.estimate_pairs_after_pairing."""

from hashlib import md5

import numpy as np
import pandas as pd

from catalog.astronomical_years import add_astronomical_year
from catalog.distance import distance_km
from catalog.geo_grid import add_cell_centers
from planning.estimate_pairs_after_pairing import (
    RADIUS_KM,
    Cell,
    candidates_of_block,
    compose_pairs,
    has_shock_within,
    location_id,
    pairs_of_block,
    quiet_years,
    random_data,
    shocks_by_year,
)
from tests.cells import CELL_A, CELL_B, CELL_C, CELL_D
from tests.events import EventRow, make_events

POINT_DEPTH = 10.0
FIRST_YEAR, LAST_YEAR = 2014, 2021


def event(event_id: int, year: int, place: tuple[float, float]) -> EventRow:
    return (event_id, f'{year}-04-20 03:00', place[0], place[1], POINT_DEPTH, 5.5)


def prepare(*rows: EventRow) -> pd.DataFrame:
    return add_astronomical_year(add_cell_centers(make_events(*rows)))


def without_a_quiet_year(events: pd.DataFrame) -> int:
    """The events of the block whose list of quiet years is empty."""
    candidates, _, _ = candidates_of_block(events, FIRST_YEAR, LAST_YEAR)
    return sum(1 for options in candidates if not options)


def test_two_events_can_take_each_others_year() -> None:
    # The year 2015 is quiet in cell B and the year 2016 in cell A.
    events = prepare(
        event(1, 2015, CELL_A),
        event(2, 2016, CELL_B),
    )
    years = range(FIRST_YEAR, LAST_YEAR + 1)

    assert quiet_years(*CELL_A, 2015, years, shocks_by_year(events, years)) == [
        2014, 2016, 2017, 2018]
    assert quiet_years(*CELL_B, 2016, years, shocks_by_year(events, years)) == [
        2014, 2015, 2017, 2018, 2019]
    assert without_a_quiet_year(events) == 0


def test_the_example_of_the_rule() -> None:
    # The example of article 2.2.7: four events, their sequences of candidates
    # and their numbers in the queue.
    cells = [CELL_A, CELL_B, CELL_C, CELL_D]
    years_of_events = [2015, 2016, 2016, 2017]            # A, B, C, D
    queue_numbers = [0.71, 0.12, 0.55, 0.33]
    orders = [[2017, 2016], [2015, 2017], [2017, 2015], [2016, 2015]]

    quiet = compose_pairs(cells, years_of_events, queue_numbers, orders)

    assert quiet == [2016, 2015, 2017, 2016]


def test_the_chain_dissolves_when_no_event_answers() -> None:
    # The same example with another sequence of candidates for D.
    cells = [CELL_A, CELL_B, CELL_C, CELL_D]
    years_of_events = [2015, 2016, 2016, 2017]            # A, B, C, D
    queue_numbers = [0.71, 0.12, 0.55, 0.33]
    orders = [[2017, 2016], [2015, 2017], [2017, 2015], [2015, 2016]]

    quiet = compose_pairs(cells, years_of_events, queue_numbers, orders)

    assert quiet == [2016, 2015, None, None]


def test_a_chain_of_three_events() -> None:
    # A takes the year of B, B the year of C, and C the year of A.
    cells = [CELL_A, CELL_B, CELL_C]
    years_of_events = [2015, 2016, 2017]
    queue_numbers = [0.1, 0.2, 0.3]
    orders = [[2016, 2017], [2017], [2016, 2015]]

    assert compose_pairs(cells, years_of_events, queue_numbers, orders) == [
        2016, 2017, 2015]


def test_an_event_whose_year_nobody_takes_is_dropped() -> None:
    # A quiet year exists, but no other event would take the year 2015 back.
    assert compose_pairs([CELL_A], [2015], [0.5], [[2016, 2017]]) == [None]


def test_two_events_of_one_year_share_one_partner() -> None:
    # The year 2016 has one event, so only one event of 2015 can take it.
    cells = [CELL_A, CELL_C, CELL_B]                        # A, C, B
    years_of_events = [2015, 2015, 2016]
    queue_numbers = [0.1, 0.3, 0.2]
    orders = [[2016, 2017], [2016, 2017], [2015, 2017]]

    assert compose_pairs(cells, years_of_events, queue_numbers, orders) == [
        2016, None, 2015]


def test_a_year_of_a_cell_is_taken_by_one_event_only() -> None:
    # Both events of cell A can take only the year 2017, and an event of 2017
    # in cell B can answer either of them.
    cells = [CELL_A, CELL_A, CELL_B]
    years_of_events = [2015, 2016, 2017]
    queue_numbers = [0.1, 0.2, 0.3]
    orders = [[2017], [2017], [2015, 2016]]

    assert compose_pairs(cells, years_of_events, queue_numbers, orders) == [
        2017, None, 2015]


def test_the_quiet_year_stays_inside_the_window() -> None:
    # Four years apart: outside the window of three years.
    events = prepare(
        event(1, 2014, CELL_A),
        event(2, 2018, CELL_B),
    )
    years = range(FIRST_YEAR, LAST_YEAR + 1)

    assert 2018 not in quiet_years(*CELL_A, 2014, years, shocks_by_year(events, years))
    assert 2014 not in quiet_years(*CELL_B, 2018, years, shocks_by_year(events, years))


def test_an_event_inside_a_busy_neighbourhood_has_no_quiet_year() -> None:
    events = prepare(
        event(1, 2014, CELL_A),
        event(2, 2015, CELL_A),
        event(3, 2016, CELL_A),
        event(4, 2017, CELL_A),
    )
    years = range(FIRST_YEAR, LAST_YEAR + 1)

    assert quiet_years(*CELL_A, 2014, years, shocks_by_year(events, years)) == []
    assert quiet_years(*CELL_A, 2015, years, shocks_by_year(events, years)) == [2018]
    assert without_a_quiet_year(events) == 1


def test_a_year_with_a_shock_within_200_km_is_not_quiet() -> None:
    # The event of 2014 stands 167 km from the centre of cell B and the event
    # of 2018 245 km: the year 2014 is not quiet there, the year 2018 is.
    events = prepare(
        event(1, 2014, (1.0, 6.5)),
        event(2, 2018, (1.0, 7.2)),
    )
    years = range(FIRST_YEAR, LAST_YEAR + 1)

    assert quiet_years(*CELL_B, 2016, years, shocks_by_year(events, years)) == [
        2015, 2017, 2018, 2019]


def test_the_box_around_a_cell_holds_the_whole_circle() -> None:
    # At high latitudes one degree of longitude is short. The square cut
    # around the cell before the distances are computed must still contain
    # every shock of the circle of 200 km and nothing beyond it is accepted,
    # also on both sides of the 180th meridian.
    generator = np.random.default_rng(2026)
    places = ((-54.0, 5.0), (54.0, 5.0), (-20.0, 179.5), (35.0, -179.8))
    for latitude, longitude in places:
        longitudes = longitude + generator.uniform(-3.2, 3.2, 3000)
        shocks = np.column_stack([
            latitude + generator.uniform(-1.8, 1.8, 3000),
            (longitudes + 180.0) % 360.0 - 180.0,
        ])
        distances = distance_km(latitude, longitude, shocks[:, 0], shocks[:, 1])
        inside = distances <= RADIUS_KM
        for shock, is_inside in zip(shocks, inside, strict=True):
            found = has_shock_within(latitude, longitude, shock[None, :])
            assert found == bool(is_inside)


def test_the_circle_crosses_the_180th_meridian() -> None:
    # Two degrees of longitude at this latitude are 182 km: the shock on the
    # other side of the meridian is within the circle; one more half degree
    # puts it outside.
    centre = (-35.0, -179.0)
    assert has_shock_within(*centre, np.array([[-35.0, 179.0]]))
    assert not has_shock_within(*centre, np.array([[-35.0, 178.5]]))


def test_the_random_data_of_an_event_are_reproducible() -> None:
    first = random_data(*CELL_A, 2015, [2014, 2016, 2017], run=0)
    again = random_data(*CELL_A, 2015, [2014, 2016, 2017], run=0)

    assert first == again
    assert first[0] == float(np.random.default_rng(
        [20250601, location_id(*CELL_A), 2015]).random())
    # Another cell, another year or another run gives other draws.
    assert random_data(*CELL_B, 2015, [2014, 2016, 2017], run=0) != first
    assert random_data(*CELL_A, 2016, [2014, 2015, 2017], run=0) != first
    assert random_data(*CELL_A, 2015, [2014, 2016, 2017], run=1) != first
    assert random_data(*CELL_A, 2015, [], run=0) == (first[0], [])


def test_the_identifier_of_a_cell_follows_the_protocol() -> None:
    key = f'{round(CELL_A[0], 4)},{round(CELL_A[1], 4)}'.encode()
    expected = int.from_bytes(md5(key).digest(), 'big') % (2**32)

    assert location_id(*CELL_A) == expected
    assert location_id(*CELL_B) != expected


def test_every_run_keeps_the_rules_of_the_pairs() -> None:
    # On a random structure of events: every quiet year is admissible, a
    # year of a cell is taken by one event, and every year is a quiet year
    # as often as it is the year of an event.
    generator = np.random.default_rng(7)
    years = list(range(2014, 2022))
    cells: list[Cell] = []
    years_of_events: list[int] = []
    candidates: list[list[int]] = []
    for k in range(400):
        cell = (float(2 * k % 90), float(3 * k % 180))
        year = int(generator.choice(years))
        options = [other for other in years
                   if other != year and abs(other - year) <= 3
                   and generator.random() < 0.5]
        cells.append(cell)
        years_of_events.append(year)
        candidates.append(options)

    for run in range(5):
        quiet = pairs_of_block(candidates, cells, years_of_events, run)
        kept = [i for i, year in enumerate(quiet) if year is not None]
        assert all(quiet[i] in candidates[i] for i in kept)
        taken = [(cells[i], quiet[i]) for i in kept]
        assert len(set(taken)) == len(taken)
        as_event = [sum(1 for i in kept if years_of_events[i] == year)
                    for year in years]
        as_quiet = [sum(1 for i in kept if quiet[i] == year) for year in years]
        assert as_event == as_quiet
