"""Names for what the code passes from function to function: the event tables
with their columns, and the lists of the pairing.

The names do not make new types: to Python an event table is a DataFrame and
a list of candidates is a list of lists. The names stand in the signatures so
that a reader sees at once what a function takes and what it returns. Each
name here says what its table or its lists hold; a table with other columns
besides those of its name stands wherever the name stands.
"""

import numpy as np
import pandas as pd

Events = pd.DataFrame
"""One row to a record of the ISC-GEM catalog, with the six columns the study
works with:
- event_id: the number of the record in the catalog;
- time: the moment of the event, Universal Time, without time zone;
- latitude, longitude: the epicentre of the event, in degrees;
- depth_km: the depth of the event, in kilometres;
- magnitude: the moment magnitude Mw."""

EventsWithYear = pd.DataFrame
"""The Events table and one column more: astronomical_year, the astronomical
year of the event (article 2.1.1). It lasts from the spring ingress of that
year to the next one."""

EventsWithCell = pd.DataFrame
"""The Events table and two columns more: cell_latitude and cell_longitude,
the centre of the cell of the grid that holds the event (article 2.1.4)."""

EventsWithYearAndCell = pd.DataFrame
"""The Events table with the three columns above: astronomical_year,
cell_latitude and cell_longitude. This is the table load_events of
planning/estimate_pairs_after_pairing returns, from which the events of a
block are taken with their years and cells."""

RemovedCounts = dict[str, int]
"""For each fixed filter of catalog/filters.py, by its name, the number of
records it removed."""

# The pairing of article 2.2. Candidates, Cells, YearsOfEvents and
# QueueNumbers, and the QuietYears a function returns, are read together:
# the i-th place of each of them speaks of the i-th event of the block.

Cell = tuple[float, float]
"""The centre of a cell of the grid, in degrees: (latitude, longitude). The
centre names the cell (article 2.1.4), the location of the pairs."""

Candidates = list[list[int]]
"""For each event, the years admissible as its quiet year (article 2.2.4).
They stand in ascending order or, where the argument is named orders, in the
random order the event got (article 2.2.8)."""

Cells = list[Cell]
"""The cell of each event."""

YearsOfEvents = list[int]
"""The astronomical year of each event, the year of its shock."""

YearsOfBlock = list[int]
"""The astronomical years of a block of the data, in ascending order."""

ShocksByYear = dict[int, np.ndarray]
"""For each year of a block, the coordinates of the shocks of that year: one
row [latitude, longitude] to a shock. A year is not quiet for a cell when
one of these points lies within 200 km of the centre of the cell (article
2.2.4)."""

TakenYears = set[tuple[Cell, int]]
"""The years of cells already taken in pair: the pair (cell, year) stands in
the set when an event of that cell took that year as its quiet year. A year
of a cell is given to one event of the cell only (article 2.2.4)."""

QueueNumbers = list[float]
"""The number in the queue of each event (article 2.2.8): a random number
from 0 to 1. The event with the smaller number starts its chain earlier."""

QuietYears = list[int | None]
"""For each event, the year it got in pair as its quiet year, or None when
the event stayed without a pair."""
