"""Tests of catalog.astronomical_years."""

import pandas as pd

from catalog.astronomical_years import add_astronomical_year, spring_ingress
from tests.events import make_events


def astronomical_years(*times: str) -> list[int]:
    """Astronomical years of events at the given times."""
    events = make_events(*[
        (number, time, 10.0, 20.0, 10.0, 5.5)
        for number, time in enumerate(times, start=1)
    ])
    return add_astronomical_year(events)['astronomical_year'].tolist()


def test_spring_ingress_is_the_march_equinox() -> None:
    # The March equinox of 2019 fell on 20 March at 21:58 UTC.
    equinox = pd.Timestamp('2019-03-20 21:58')
    ingress = spring_ingress(2019)
    assert abs(ingress - equinox) < pd.Timedelta(minutes=1)


def test_event_before_the_ingress_belongs_to_the_previous_year() -> None:
    assert astronomical_years('2019-01-20 03:00', '2019-03-20 00:00') == [2018, 2018]


def test_event_after_the_ingress_belongs_to_that_year() -> None:
    assert astronomical_years('2019-03-21 00:00', '2019-12-31 23:59') == [2019, 2019]


def test_event_at_the_ingress_itself_starts_the_new_year() -> None:
    assert astronomical_years(spring_ingress(2020).isoformat()) == [2020]


def test_years_follow_each_other_without_a_gap() -> None:
    # The last astronomical year of the study ends at the ingress of 2022.
    assert astronomical_years('2022-03-01 00:00', '2022-04-01 00:00') == [2021, 2022]
