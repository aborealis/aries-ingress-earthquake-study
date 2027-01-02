"""Astronomical years of events (article, section 2.1.1)."""

import numpy as np
import pandas as pd
import swisseph3 as swe

from helpers.type_annotations import Events, EventsWithYear

# Julian day number of 1 January 1970, 0:00 Universal Time: the epoch
# pandas Timestamp(…, unit='D') counts from.
JULIAN_DAY_OF_UNIX_EPOCH = 2440587.5
HALF_CIRCLE = 180.0
FULL_CIRCLE = 360.0
# A Julian day is one day, so the accuracy of a moment is in days too.
INGRESS_ACCURACY_DAYS = 1 / (24 * 60 * 60)


def spring_ingress(year: int) -> pd.Timestamp:
    """Universal time of the moment when the Sun enters 0° Aries.

    The moment lies in March; its day is found by halving the interval
    from 1 March to 31 March until the interval is shorter than
    INGRESS_ACCURACY_DAYS. The returned time differs from the true moment
    by less than that. It has no time zone: it is Universal Time.
    """
    before_ingress = swe.julday(year, 3, 1, 0.0)
    after_ingress = swe.julday(year, 3, 31, 0.0)
    while after_ingress - before_ingress > INGRESS_ACCURACY_DAYS:
        middle = (before_ingress + after_ingress) / 2
        if _angle_from_zero_aries(middle) < 0:
            before_ingress = middle
        else:
            after_ingress = middle
    ingress = (before_ingress + after_ingress) / 2
    return pd.Timestamp(ingress - JULIAN_DAY_OF_UNIX_EPOCH, unit='D')


def _angle_from_zero_aries(day: float) -> float:
    """Longitude of the Sun, counted from 0° Aries.

    The angle is negative before the Sun reaches 0° Aries and positive
    after it; the day is a Julian day number in Universal Time.
    """
    position = swe.calc_ut(day, swe.SE_SUN, swe.SEFLG_SWIEPH)[0]
    return position[0] if position[0] <= HALF_CIRCLE else position[0] - FULL_CIRCLE


def add_astronomical_year(events: Events) -> EventsWithYear:
    """Adds the astronomical year of each event.

    The astronomical year Y lasts from the spring ingress of the year Y to
    the next spring ingress. An event belongs to the year of the latest
    ingress that is not later than the event.
    """
    first_year = events['time'].dt.year.min()
    ingresses = np.array(
        [spring_ingress(year).to_datetime64()
         for year in range(first_year, events['time'].dt.year.max() + 2)],
        dtype='datetime64[ns]',
    )
    positions_after_ingress = np.searchsorted(
        ingresses, events['time'], side='right')
    events = events.copy()
    events['astronomical_year'] = first_year + positions_after_ingress - 1
    return events
