"""Tests of catalog_data.helpers.distance."""

import numpy as np

from catalog_data.helpers.distance import distance_km


def test_one_degree_of_longitude_on_the_equator_is_111_km() -> None:
    # Two pi times the radius of the Earth, divided by 360 degrees.
    assert round(float(distance_km(0.0, 0.0, 0.0, 1.0)), 2) == 111.19


def test_the_distance_does_not_depend_on_the_order_of_the_points() -> None:
    assert float(distance_km(10.0, 20.0, 11.0, 21.0)) == float(
        distance_km(11.0, 21.0, 10.0, 20.0))


def test_an_array_of_points_gives_an_array_of_distances() -> None:
    distances = distance_km(0.0, np.array([0.0, 1.0, 2.0]), 0.0, 0.0)

    assert distances[0] == 0.0
    assert round(float(distances[1]), 2) == 111.19
    assert round(float(distances[2]), 2) == 222.39
