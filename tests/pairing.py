"""Structures of events for the tests of the pairing."""

import numpy as np

from helpers.type_annotations import Candidates, Cells, YearsOfEvents

YEARS = list(range(2014, 2022))


def random_structure(
    generator: np.random.Generator,
) -> tuple[Candidates, Cells, YearsOfEvents]:
    """Four hundred events with their cells, years and candidates of quiet years.

    The years of the events are drawn at random. The cells repeat every 180
    events, so some cells hold two or three events. A year is a candidate of
    an event when it differs from the year of the event, lies within the
    window of three years and is drawn with the probability of one half.
    """
    cells: Cells = []
    years_of_events: YearsOfEvents = []
    candidates: Candidates = []
    for k in range(400):
        cell = (float(2 * k % 90), float(3 * k % 180))
        year = int(generator.choice(YEARS))
        options = [other for other in YEARS
                   if other != year and abs(other - year) <= 3
                   and generator.random() < 0.5]
        cells.append(cell)
        years_of_events.append(year)
        candidates.append(options)
    return candidates, cells, years_of_events
