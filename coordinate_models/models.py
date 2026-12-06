"""Імутабельні моделі точок у декартовій, полярній та сферичній системах."""

from __future__ import annotations

import math
from dataclasses import dataclass


def _validate_finite(name: str, value: float) -> None:
    """Перевіряє, що координата є скінченним числом."""
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise TypeError(f"{name} має бути числом")
    if not math.isfinite(value):
        raise ValueError(f"{name} має бути скінченним числом")


def _normalize_angle(angle: float) -> float:
    """Нормалізує кут у радіанах до діапазону [0, 2π)."""
    normalized = angle % (2.0 * math.pi)
    # Не повертаємо 2π через похибку остачі для значень біля повного оберту.
    return 0.0 if math.isclose(normalized, 2.0 * math.pi, abs_tol=1e-15) else normalized


@dataclass(frozen=True, slots=True)
class CartesianPoint2D:
    """Точка у двовимірній декартовій системі координат."""

    x: float
    y: float

    def __post_init__(self) -> None:
        _validate_finite("x", self.x)
        _validate_finite("y", self.y)

    @staticmethod
    def from_polar(point: PolarPoint) -> CartesianPoint2D:
        """Створює декартову точку з полярної (кут задається в радіанах)."""
        return CartesianPoint2D(
            x=point.radius * math.cos(point.angle),
            y=point.radius * math.sin(point.angle),
        )


@dataclass(frozen=True, slots=True)
class PolarPoint:
    """Точка у полярній системі: радіус та кут у радіанах."""

    radius: float
    angle: float

    def __post_init__(self) -> None:
        _validate_finite("radius", self.radius)
        _validate_finite("angle", self.angle)
        if self.radius < 0:
            raise ValueError("Радіус не може бути від'ємним")

    @staticmethod
    def from_cartesian(point: CartesianPoint2D) -> PolarPoint:
        """Створює полярну точку з декартової; кут повертається в [0, 2π)."""
        radius = math.hypot(point.x, point.y)
        angle = 0.0 if radius == 0.0 else _normalize_angle(math.atan2(point.y, point.x))
        return PolarPoint(radius=radius, angle=angle)


@dataclass(frozen=True, slots=True)
class CartesianPoint3D:
    """Точка у тривимірній декартовій системі координат."""

    x: float
    y: float
    z: float

    def __post_init__(self) -> None:
        _validate_finite("x", self.x)
        _validate_finite("y", self.y)
        _validate_finite("z", self.z)

    @staticmethod
    def from_spherical(point: SphericalPoint) -> CartesianPoint3D:
        """Створює декартову точку зі сферичної.

        convention:
        * azimuth — кут у площині XY від додатного напряму осі X;
        * polar_angle — кут від додатного напряму осі Z, [0, π].
        Обидва кути задаються в радіанах.
        """
        sin_polar = math.sin(point.polar_angle)
        return CartesianPoint3D(
            x=point.radius * sin_polar * math.cos(point.azimuth),
            y=point.radius * sin_polar * math.sin(point.azimuth),
            z=point.radius * math.cos(point.polar_angle),
        )


@dataclass(frozen=True, slots=True)
class SphericalPoint:
    """Сферична точка: радіус, азимут і полярний кут (у радіанах)."""

    radius: float
    azimuth: float
    polar_angle: float

    def __post_init__(self) -> None:
        _validate_finite("radius", self.radius)
        _validate_finite("azimuth", self.azimuth)
        _validate_finite("polar_angle", self.polar_angle)
        if self.radius < 0:
            raise ValueError("Радіус не може бути від'ємним")
        if not 0.0 <= self.polar_angle <= math.pi:
            raise ValueError("Полярний кут має належати діапазону [0, π]")

    @staticmethod
    def from_cartesian(point: CartesianPoint3D) -> SphericalPoint:
        """Створює сферичну точку з декартової."""
        radius = math.sqrt(point.x * point.x + point.y * point.y + point.z * point.z)
        if radius == 0.0:
            # Для початку координат кути не визначені, тому домовляємося про нулі.
            return SphericalPoint(radius=0.0, azimuth=0.0, polar_angle=0.0)

        azimuth = _normalize_angle(math.atan2(point.y, point.x))
        cos_polar = max(-1.0, min(1.0, point.z / radius))
        polar_angle = math.acos(cos_polar)
        return SphericalPoint(
            radius=radius,
            azimuth=azimuth,
            polar_angle=polar_angle,
        )
