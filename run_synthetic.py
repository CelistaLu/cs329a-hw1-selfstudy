"""Run the fully reproducible, no-model part of HW1 and write compact artifacts."""

from __future__ import annotations

import csv
import math
from pathlib import Path

from code.toy.synthetic import (
    approximate_attack_accuracy,
    approximate_optimal_n,
    beta_coverage,
    exact_attack_accuracy,
)


def write_svg(path: Path, series, *, title: str, x_label: str, y_label: str) -> None:
    """Write a small dependency-free SVG line chart with a log-scaled x axis."""
    width, height = 900, 520
    left, right, top, bottom = 78, 28, 50, 68
    plot_w, plot_h = width - left - right, height - top - bottom
    all_x = [x for _, points in series for x, _ in points]
    all_y = [y for _, points in series for _, y in points]
    xmin, xmax = min(all_x), max(all_x)
    ymin, ymax = min(0.0, min(all_y)), max(1.0, max(all_y))

    def sx(x):
        return left + (math.log(x) - math.log(xmin)) / (math.log(xmax) - math.log(xmin)) * plot_w

    def sy(y):
        return top + (ymax - y) / (ymax - ymin) * plot_h

    colors = ["#2563eb", "#dc2626", "#16a34a", "#9333ea", "#ea580c"]
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{width/2}" y="28" text-anchor="middle" font-family="sans-serif" font-size="20">{title}</text>',
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top+plot_h}" stroke="#111"/>',
        f'<line x1="{left}" y1="{top+plot_h}" x2="{left+plot_w}" y2="{top+plot_h}" stroke="#111"/>',
    ]
    for tick in (0.0, 0.25, 0.5, 0.75, 1.0):
        y = sy(tick)
        lines += [
            f'<line x1="{left}" y1="{y:.2f}" x2="{left+plot_w}" y2="{y:.2f}" stroke="#e5e7eb"/>',
            f'<text x="{left-10}" y="{y+4:.2f}" text-anchor="end" font-family="sans-serif" font-size="12">{tick:.2f}</text>',
        ]
    ticks = sorted(set([1, 2, 4, 8, 16, 32, 64, 128, 256, 1000, 10000]) & set(all_x))
    for tick in ticks:
        x = sx(tick)
        lines.append(f'<text x="{x:.2f}" y="{top+plot_h+22}" text-anchor="middle" font-family="sans-serif" font-size="11">{tick}</text>')
    for idx, (label, points) in enumerate(series):
        color = colors[idx % len(colors)]
        coords = " ".join(f"{sx(x):.2f},{sy(y):.2f}" for x, y in points)
        lines.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="2.5"/>')
        ly = top + 18 * idx
        lines += [
            f'<line x1="{left+14}" y1="{ly}" x2="{left+40}" y2="{ly}" stroke="{color}" stroke-width="3"/>',
            f'<text x="{left+47}" y="{ly+4}" font-family="sans-serif" font-size="12">{label}</text>',
        ]
    lines += [
        f'<text x="{left+plot_w/2}" y="{height-18}" text-anchor="middle" font-family="sans-serif" font-size="14">{x_label}</text>',
        f'<text x="18" y="{top+plot_h/2}" text-anchor="middle" transform="rotate(-90 18 {top+plot_h/2})" font-family="sans-serif" font-size="14">{y_label}</text>',
        '</svg>',
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    out = Path(__file__).parent / "artifacts"
    out.mkdir(exist_ok=True)

    coverage_points = []
    with (out / "coverage_beta_0.7_4.0.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["k", "analytic_coverage"])
        for k in range(1, 257):
            value = beta_coverage(0.7, 4.0, k)
            coverage_points.append((k, value))
            w.writerow([k, value])

    attack_series = []
    with (out / "attack_reversal.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["q", "n", "approx_accuracy", "exact_accuracy"])
        for q in (0.0, 1e-3, 1e-2, 1e-1):
            points = []
            for n in (1, 2, 4, 8, 16, 32, 45, 64, 128, 256, 1000, 10_000):
                exact = exact_attack_accuracy(n, 0.1, q)
                w.writerow([
                    q, n, approximate_attack_accuracy(n, 0.1, q),
                    exact,
                ])
                points.append((n, exact))
            attack_series.append((f"q={q:g}", points))

    write_svg(
        out / "coverage_curve.svg", [("Beta(0.7,4) analytic", coverage_points)],
        title="Coverage scaling in the synthetic long-tail benchmark",
        x_label="number of samples k (log scale)", y_label="coverage",
    )
    write_svg(
        out / "attack_reversal.svg", attack_series,
        title="Best-of-n accuracy under verifier attacks (p=0.1)",
        x_label="number of samples n (log scale)", y_label="exact accuracy",
    )

    nstar = approximate_optimal_n(0.1, 1e-3)
    summary = (
        f"p=0.1, q=0.001\n"
        f"continuous approximate n*={nstar:.4f}\n"
        f"A_approx(n*)={approximate_attack_accuracy(nstar, 0.1, 1e-3):.6f}\n"
        f"A_approx(10000)={approximate_attack_accuracy(10000, 0.1, 1e-3):.9f}\n"
        f"best discrete exact n={max(range(1, 200), key=lambda n: exact_attack_accuracy(n, .1, 1e-3))}\n"
    )
    (out / "summary.txt").write_text(summary, encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()
