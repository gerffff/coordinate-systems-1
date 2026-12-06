"""Бенчмарки обчислення відстаней для 2D та 3D."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from statistics import median
from time import perf_counter
from typing import Callable, Sequence, TypeVar

from .distances import (
    euclidean_distance_2d,
    euclidean_distance_3d,
    polar_distance,
    spherical_arc_distance,
    spherical_chord_distance,
)
from .models import (
    CartesianPoint2D,
    CartesianPoint3D,
    PolarPoint,
    SphericalPoint,
)

PointA = TypeVar("PointA")
PointB = TypeVar("PointB")
Pair = tuple[PointA, PointB]
DistanceFunction = Callable[[PointA, PointB], float]


@dataclass(frozen=True, slots=True)
class BenchmarkResult:
    """Медіанний час виконання одного підходу."""

    name: str
    median_seconds: float
    checksum: float


def _generate_2d_data(
    pair_count: int, rng: random.Random
) -> tuple[list[Pair[PolarPoint, PolarPoint]], list[Pair[CartesianPoint2D, CartesianPoint2D]]]:
    polar_pairs: list[Pair[PolarPoint, PolarPoint]] = []
    cartesian_pairs: list[Pair[CartesianPoint2D, CartesianPoint2D]] = []

    for _ in range(pair_count):
        first = PolarPoint(
            radius=rng.uniform(0.0, 1_000.0),
            angle=rng.uniform(0.0, 2.0 * math.pi),
        )
        second = PolarPoint(
            radius=rng.uniform(0.0, 1_000.0),
            angle=rng.uniform(0.0, 2.0 * math.pi),
        )
        polar_pairs.append((first, second))
        # Конвертація виконується до запуску таймера.
        cartesian_pairs.append(
            (CartesianPoint2D.from_polar(first), CartesianPoint2D.from_polar(second))
        )

    return polar_pairs, cartesian_pairs


def _generate_3d_data(
    pair_count: int, rng: random.Random
) -> tuple[list[Pair[SphericalPoint, SphericalPoint]], list[Pair[CartesianPoint3D, CartesianPoint3D]]]:
    spherical_pairs: list[Pair[SphericalPoint, SphericalPoint]] = []
    cartesian_pairs: list[Pair[CartesianPoint3D, CartesianPoint3D]] = []

    for _ in range(pair_count):
        # Один радіус на пару — обов'язкова умова для дугової відстані.
        radius = rng.uniform(1.0, 1_000.0)
        # Такий спосіб вибору polar_angle дає рівномірний розподіл напрямків на сфері.
        first = SphericalPoint(
            radius=radius,
            azimuth=rng.uniform(0.0, 2.0 * math.pi),
            polar_angle=math.acos(rng.uniform(-1.0, 1.0)),
        )
        second = SphericalPoint(
            radius=radius,
            azimuth=rng.uniform(0.0, 2.0 * math.pi),
            polar_angle=math.acos(rng.uniform(-1.0, 1.0)),
        )
        spherical_pairs.append((first, second))
        # Конвертація виконується до запуску таймера.
        cartesian_pairs.append(
            (CartesianPoint3D.from_spherical(first), CartesianPoint3D.from_spherical(second))
        )

    return spherical_pairs, cartesian_pairs


def _measure_once(
    pairs: Sequence[Pair[PointA, PointB]],
    distance_function: DistanceFunction[PointA, PointB],
) -> tuple[float, float]:
    """Вимірює лише цикл обчислення відстаней та повертає час і контрольну суму."""
    checksum = 0.0
    start = perf_counter()
    for first, second in pairs:
        checksum += distance_function(first, second)
    elapsed = perf_counter() - start
    return elapsed, checksum


def _benchmark_approach(
    name: str,
    pairs: Sequence[Pair[PointA, PointB]],
    distance_function: DistanceFunction[PointA, PointB],
    repeats: int,
) -> BenchmarkResult:
    times: list[float] = []
    checksums: list[float] = []

    # Нерозрахунковий прогрів; його час не потрапляє до результатів.
    _measure_once(pairs, distance_function)

    for _ in range(repeats):
        elapsed, checksum = _measure_once(pairs, distance_function)
        times.append(elapsed)
        checksums.append(checksum)

    return BenchmarkResult(
        name=name,
        median_seconds=median(times),
        checksum=median(checksums),
    )


def run_benchmarks(
    pair_count: int = 100_000,
    repeats: int = 5,
    seed: int = 2026,
) -> tuple[list[BenchmarkResult], list[BenchmarkResult]]:
    """Запускає 2D та 3D бенчмарки; підготовка даних не входить у заміри."""
    if pair_count <= 0:
        raise ValueError("Кількість пар має бути більшою за нуль")
    if repeats < 5:
        raise ValueError("Для лабораторної роботи потрібно щонайменше 5 вимірювань")

    rng = random.Random(seed)

    # 2D: генерація полярних пар і попередня конвертація виконуються до вимірювань.
    polar_pairs, cartesian_2d_pairs = _generate_2d_data(pair_count, rng)
    results_2d = [
        _benchmark_approach("Полярні координати (теорема косинусів)", polar_pairs, polar_distance, repeats),
        _benchmark_approach("Декартові координати (евклідова формула)", cartesian_2d_pairs, euclidean_distance_2d, repeats),
    ]

    # 3D: радіуси всередині кожної сферичної пари однакові.
    spherical_pairs, cartesian_3d_pairs = _generate_3d_data(pair_count, rng)
    results_3d = [
        _benchmark_approach("Сферичні координати (хорда)", spherical_pairs, spherical_chord_distance, repeats),
        _benchmark_approach("Сферичні координати (дуга)", spherical_pairs, spherical_arc_distance, repeats),
        _benchmark_approach("Декартові координати (евклідова формула)", cartesian_3d_pairs, euclidean_distance_3d, repeats),
    ]

    return results_2d, results_3d
