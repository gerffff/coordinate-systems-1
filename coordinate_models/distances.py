"""Функції обчислення відстаней у 2D та 3D просторах."""

from __future__ import annotations

import math

from .models import CartesianPoint2D, CartesianPoint3D, PolarPoint, SphericalPoint


def euclidean_distance_2d(first: CartesianPoint2D, second: CartesianPoint2D) -> float:
    """Евклідова відстань між двома точками у 2D-декартових координатах."""
    return math.hypot(second.x - first.x, second.y - first.y)


def polar_distance(first: PolarPoint, second: PolarPoint) -> float:
    """Відстань між полярними точками за теоремою косинусів."""
    squared_distance = (
        first.radius**2
        + second.radius**2
        - 2.0 * first.radius * second.radius * math.cos(first.angle - second.angle)
    )
    # Через округлення вираз для однакових точок іноді може стати трохи від'ємним.
    return math.sqrt(max(0.0, squared_distance))


def euclidean_distance_3d(first: CartesianPoint3D, second: CartesianPoint3D) -> float:
    """Евклідова відстань між двома точками у 3D-декартових координатах."""
    return math.sqrt(
        (second.x - first.x) ** 2
        + (second.y - first.y) ** 2
        + (second.z - first.z) ** 2
    )


def _spherical_direction_dot(first: SphericalPoint, second: SphericalPoint) -> float:
    """Скалярний добуток одиничних радіус-векторів двох сферичних точок."""
    value = (
        math.sin(first.polar_angle)
        * math.sin(second.polar_angle)
        * math.cos(first.azimuth - second.azimuth)
        + math.cos(first.polar_angle) * math.cos(second.polar_angle)
    )
    # Арккосинус і формула хорди чутливі до виходу за [-1, 1] через округлення.
    return max(-1.0, min(1.0, value))


def spherical_chord_distance(first: SphericalPoint, second: SphericalPoint) -> float:
    """Пряма відстань (хорда) між сферичними точками; радіуси можуть різнитися."""
    dot = _spherical_direction_dot(first, second)
    squared_distance = (
        first.radius**2
        + second.radius**2
        - 2.0 * first.radius * second.radius * dot
    )
    return math.sqrt(max(0.0, squared_distance))


def spherical_arc_distance(first: SphericalPoint, second: SphericalPoint) -> float:
    """Дугова відстань великого кола для точок на одній сфері.

    Для цієї формули радіуси точок мають бути однаковими. Невелика похибка
    порівняння допускається для чисел з плаваючою комою.
    """
    if first.radius != second.radius:
        raise ValueError("Для дугової відстані радіуси обох точок мають бути однаковими")

    central_angle = math.acos(_spherical_direction_dot(first, second))
    return first.radius * central_angle
