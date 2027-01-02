"""Cells of the geographic grid of locations (article, section 2.1.4)."""

import numpy as np

from helpers.type_annotations import Events, EventsWithCell

# --- Geographic grid (article 2.1.4) ---
CELL_SIZE_DEGREES = 2.0
CELL_COLUMNS = ['cell_latitude', 'cell_longitude']


def add_cell_centers(events: Events) -> EventsWithCell:
    """Adds the coordinates of the centre of the cell holding each event.

    The cells are CELL_SIZE_DEGREES by CELL_SIZE_DEGREES and the grid starts
    at the point (0°, 0°), so the centres have odd coordinates: (1, 1),
    (1, -1), (3, 1), and so on. A point on the common boundary of two cells
    belongs to the cell for which the boundary is its lower boundary.
    """
    half_cell = CELL_SIZE_DEGREES / 2
    events = events.copy()
    cell_centres = {'latitude': 'cell_latitude', 'longitude': 'cell_longitude'}
    for coordinate, cell_center in cell_centres.items():
        cell_index = np.floor(events[coordinate] / CELL_SIZE_DEGREES)
        events[cell_center] = cell_index * CELL_SIZE_DEGREES + half_cell
    return events
