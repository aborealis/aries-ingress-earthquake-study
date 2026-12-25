"""Structures of events for the tests of the pairing."""

import numpy as np

from planning.estimate_pairs_after_pairing import Cell

YEARS = list(range(2014, 2022))


def random_structure(generator: np.random.Generator) -> tuple[
    list[list[int]],  # the candidates of quiet years of each event
    list[Cell],       # the centre of the cell of each event
    list[int]         # the year of each event
]:
    """Four hundred events with their cells, years and candidates of quiet years.

    The years of the events are drawn at random. The cells repeat every 180
    events, so some cells hold two or three events. A year is a candidate of
    an event when it differs from the year of the event, lies within the
    window of three years and is drawn with the probability of one half.
    """
    cells: list[Cell] = []
    years_of_events: list[int] = []
    candidates: list[list[int]] = []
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
