"""Centres of cells used by the tests of the pairing."""

# Four degrees of longitude apart on the equator: about 445 km.
CELL_A: tuple[float, float] = (1.0, 1.0)
CELL_B: tuple[float, float] = (1.0, 5.0)
CELL_C: tuple[float, float] = (1.0, 9.0)
CELL_D: tuple[float, float] = (1.0, 13.0)
CELLS: list[tuple[float, float]] = [CELL_A, CELL_B, CELL_C, CELL_D]
