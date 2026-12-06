"""Демонстрація перетворень і запуск бенчмарків."""

from __future__ import annotations

import argparse
import math

from .benchmark import BenchmarkResult, run_benchmarks
from .models import CartesianPoint2D, CartesianPoint3D, PolarPoint, SphericalPoint


def _print_results(title: str, results: list[BenchmarkResult]) -> None:
    print(f"\n{title}")
    print(f"{'Підхід':57} {'Медіана, мс':>13}")
    print("-" * 72)
    for result in results:
        print(f"{result.name:57} {result.median_seconds * 1_000:13.3f}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Лабораторна робота №1: моделі систем координат")
    parser.add_argument("--pairs", type=int, default=100_000, help="кількість пар точок (типово: 100000)")
    parser.add_argument("--repeats", type=int, default=5, help="кількість вимірювань (мінімум: 5)")
    parser.add_argument("--seed", type=int, default=2026, help="початкове значення генератора випадкових чисел")
    args = parser.parse_args()

    print("ЛАБОРАТОРНА РОБОТА №1 — ПРОГРАМНІ МОДЕЛІ СИСТЕМ КООРДИНАТ")
    print("\n=== Перевірка перетворень ===")

    point_2d = CartesianPoint2D(3.0, 4.0)
    polar_2d = PolarPoint.from_cartesian(point_2d)
    restored_2d = CartesianPoint2D.from_polar(polar_2d)
    error_2d = max(abs(point_2d.x - restored_2d.x), abs(point_2d.y - restored_2d.y))
    print(f"2D, початкова декартова точка: {point_2d}")
    print(f"2D, після перетворення в полярну: {polar_2d}")
    print(f"2D, після зворотного перетворення: {restored_2d}")
    print(f"2D, максимальна похибка: {error_2d:.3e} — {'OK' if error_2d <= 1e-9 else 'ПОМИЛКА'}")

    point_3d = CartesianPoint3D(2.0, -3.0, 6.0)
    spherical_3d = SphericalPoint.from_cartesian(point_3d)
    restored_3d = CartesianPoint3D.from_spherical(spherical_3d)
    error_3d = max(
        abs(point_3d.x - restored_3d.x),
        abs(point_3d.y - restored_3d.y),
        abs(point_3d.z - restored_3d.z),
    )
    print(f"\n3D, початкова декартова точка: {point_3d}")
    print(f"3D, після перетворення у сферичну: {spherical_3d}")
    print(f"3D, після зворотного перетворення: {restored_3d}")
    print(f"3D, максимальна похибка: {error_3d:.3e} — {'OK' if error_3d <= 1e-9 else 'ПОМИЛКА'}")

    print("\n=== Бенчмаркінг ===")
    print(f"Кількість пар: {args.pairs:,}; кількість вимірювань: {args.repeats}; seed: {args.seed}")
    print("Генерація та конвертація даних не входять у час вимірювання.")
    results_2d, results_3d = run_benchmarks(args.pairs, args.repeats, args.seed)
    _print_results("2D", results_2d)
    _print_results("3D", results_3d)

    print("\nПеревірка завершена. Контрольні суми обчислень наведені нижче:")
    for result in results_2d + results_3d:
        print(f"- {result.name}: {result.checksum:.6f}")


if __name__ == "__main__":
    main()
