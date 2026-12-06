"""Автоматичні тести моделей, перетворень та формул відстані."""

import math
import unittest
from dataclasses import FrozenInstanceError

from coordinate_models import (
    CartesianPoint2D,
    CartesianPoint3D,
    PolarPoint,
    SphericalPoint,
    euclidean_distance_2d,
    euclidean_distance_3d,
    polar_distance,
    spherical_arc_distance,
    spherical_chord_distance,
)


class CoordinateConversionTests(unittest.TestCase):
    def assertClose(self, first: float, second: float, places: int = 9) -> None:
        self.assertAlmostEqual(first, second, places=places)

    def test_2d_cartesian_polar_round_trip(self) -> None:
        points = [
            CartesianPoint2D(3.0, 4.0),
            CartesianPoint2D(-5.0, 2.0),
            CartesianPoint2D(0.0, -7.0),
            CartesianPoint2D(0.0, 0.0),
        ]
        for original in points:
            with self.subTest(point=original):
                restored = CartesianPoint2D.from_polar(PolarPoint.from_cartesian(original))
                self.assertClose(original.x, restored.x)
                self.assertClose(original.y, restored.y)

    def test_3d_cartesian_spherical_round_trip(self) -> None:
        points = [
            CartesianPoint3D(2.0, -3.0, 6.0),
            CartesianPoint3D(-4.0, 1.5, -2.0),
            CartesianPoint3D(0.0, 0.0, 5.0),
            CartesianPoint3D(0.0, 0.0, 0.0),
        ]
        for original in points:
            with self.subTest(point=original):
                restored = CartesianPoint3D.from_spherical(SphericalPoint.from_cartesian(original))
                self.assertClose(original.x, restored.x)
                self.assertClose(original.y, restored.y)
                self.assertClose(original.z, restored.z)

    def test_models_are_immutable(self) -> None:
        point = CartesianPoint2D(1.0, 2.0)
        with self.assertRaises(FrozenInstanceError):
            point.x = 10.0  # type: ignore[misc]

    def test_negative_radius_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            PolarPoint(-1.0, 0.0)
        with self.assertRaises(ValueError):
            SphericalPoint(-1.0, 0.0, math.pi / 2)

    def test_spherical_polar_angle_range_is_checked(self) -> None:
        with self.assertRaises(ValueError):
            SphericalPoint(1.0, 0.0, math.pi + 0.1)


class DistanceTests(unittest.TestCase):
    def test_2d_euclidean_distance(self) -> None:
        self.assertAlmostEqual(
            euclidean_distance_2d(CartesianPoint2D(0.0, 0.0), CartesianPoint2D(3.0, 4.0)),
            5.0,
        )

    def test_2d_polar_distance(self) -> None:
        first = PolarPoint(1.0, 0.0)
        second = PolarPoint(1.0, math.pi / 2)
        self.assertAlmostEqual(polar_distance(first, second), math.sqrt(2.0))

    def test_3d_euclidean_distance(self) -> None:
        self.assertAlmostEqual(
            euclidean_distance_3d(CartesianPoint3D(0.0, 0.0, 0.0), CartesianPoint3D(1.0, 2.0, 2.0)),
            3.0,
        )

    def test_spherical_chord_distance(self) -> None:
        first = SphericalPoint(1.0, 0.0, math.pi / 2)
        second = SphericalPoint(1.0, math.pi / 2, math.pi / 2)
        self.assertAlmostEqual(spherical_chord_distance(first, second), math.sqrt(2.0))

    def test_spherical_arc_distance(self) -> None:
        first = SphericalPoint(2.0, 0.0, math.pi / 2)
        second = SphericalPoint(2.0, math.pi / 2, math.pi / 2)
        self.assertAlmostEqual(spherical_arc_distance(first, second), math.pi)

    def test_arc_distance_requires_equal_radii(self) -> None:
        first = SphericalPoint(2.0, 0.0, math.pi / 2)
        second = SphericalPoint(3.0, math.pi / 2, math.pi / 2)
        with self.assertRaises(ValueError):
            spherical_arc_distance(first, second)


if __name__ == "__main__":
    unittest.main()
