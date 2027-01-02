"""Centres of cells used by the tests of the pairing."""

from helpers.type_annotations import Cell, Cells

# Four degrees of longitude apart on the equator: about 445 km.
CELL_A: Cell = (1.0, 1.0)
CELL_B: Cell = (1.0, 5.0)
CELL_C: Cell = (1.0, 9.0)
CELL_D: Cell = (1.0, 13.0)
CELLS: Cells = [CELL_A, CELL_B, CELL_C, CELL_D]
