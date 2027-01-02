"""Distance between two points on the surface of the Earth."""

import numpy as np
import numpy.typing as npt

EARTH_RADIUS_KM = 6371.0


def distance_km(
    latitude_1: npt.ArrayLike,
    longitude_1: npt.ArrayLike,
    latitude_2: npt.ArrayLike,
    longitude_2: npt.ArrayLike,
) -> npt.NDArray[np.float64]:
    """Distance between two points of the surface of the Earth, in kilometres.

    The points are given by their latitude and longitude in degrees. An
    argument may also be an array: then the distances of the pairs of points
    are returned.
    """
    latitude_1 = np.radians(latitude_1)
    longitude_1 = np.radians(longitude_1)
    latitude_2 = np.radians(latitude_2)
    longitude_2 = np.radians(longitude_2)
    d_latitude = latitude_2 - latitude_1
    d_longitude = longitude_2 - longitude_1
    haversine = (
        np.sin(d_latitude / 2) ** 2
        + np.cos(latitude_1) * np.cos(latitude_2)
        * np.sin(d_longitude / 2) ** 2
    )
    central_angle = 2 * np.arcsin(np.sqrt(haversine))
    return EARTH_RADIUS_KM * central_angle
