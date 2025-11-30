#!/usr/bin/env python3
"""
BlockReduce benchmark plotting utility.

Loads benchmark CSV, validates required columns, and generates a line chart of
mean latency (or throughput) vs input size for each algorithm. Highlights the
best performer per size and optionally uses a log-scale x-axis. Missing size
ranges are annotated on the plot for quick diagnosis.
"""

import argparse
import csv
import math
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, Iterable, List, Tuple


REQUIRED_COLUMNS = {
    "run_id",
    "timestamp",
    "algorithm",
    "block_size",
    "input_size",
    "warmup_iters",
    "measure_iters",
    "data_pattern",
    "mean_ms",
    "median_ms",
    "min_ms",
    "max_ms",
    "stddev_ms",
    "variance_flag",
    "device_name",
    "sm_version",
    "driver_version",
    "notes",
}


def load_rows(csv_path: Path, metric: str) -> List[Dict[str, str]]:
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV not found: {csv_path}")
    with csv_path.open(newline="") as f:
        reader = csv.DictReader(f)
        missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
        if metric == "throughput_gbs" and "throughput_gbs" not in reader.fieldnames:
            raise ValueError("throughput_gbs metric requested but column not present in CSV")
        rows = list(reader)
    return rows


def best_by_size(rows: Iterable[Dict[str, str]], metric: str) -> Dict[int, str]:
    higher_is_better = metric == "throughput_gbs"
    best: Dict[int, Tuple[str, float]] = {}
    for row in rows:
        size = int(float(row["input_size"]))
        value = float(row[metric])
        if math.isnan(value) or math.isinf(value):
            continue
        current = best.get(size)
        if current is None:
            best[size] = (row["algorithm"], value)
        else:
            algo, v = current
            if (higher_is_better and value > v) or (not higher_is_better and value < v):
                best[size] = (row["algorithm"], value)
    return {k: v[0] for k, v in best.items()}


def missing_ranges(sizes: Iterable[int]) -> List[Tuple[int, int]]:
    """Identify gaps where size jumps by more than 4x between consecutive entries."""
    missing: List[Tuple[int, int]] = []
    sorted_sizes = sorted(set(sizes))
    for prev, nxt in zip(sorted_sizes, sorted_sizes[1:]):
        if nxt > prev * 4:
            missing.append((prev, nxt))
    return missing


def plot_chart(rows: List[Dict[str, str]], metric: str, output: Path, log_scale: bool) -> None:
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:  # pragma: no cover - handled in tests via existence check
        raise RuntimeError("matplotlib is required for plotting") from exc

    algos = sorted({r["algorithm"] for r in rows})
    grouped: Dict[str, List[Tuple[int, float]]] = defaultdict(list)
    for r in rows:
        grouped[r["algorithm"]].append((int(float(r["input_size"])), float(r[metric])))
    for algo in algos:
        grouped[algo].sort(key=lambda t: t[0])

    best = best_by_size(rows, metric)
    sizes = [int(float(r["input_size"])) for r in rows]
    gaps = missing_ranges(sizes)

    fig, ax = plt.subplots(figsize=(8, 5))
    for algo in algos:
        xs, ys = zip(*grouped[algo])
        ax.plot(xs, ys, marker="o", label=algo)

    # Highlight best per size with a star marker.
    best_x = []
    best_y = []
    for size, algo in best.items():
        for s, v in grouped[algo]:
            if s == size:
                best_x.append(s)
                best_y.append(v)
    ax.scatter(best_x, best_y, marker="*", color="gold", edgecolors="black", zorder=5, label="best")

    ax.set_xlabel("input_size")
    ax.set_ylabel(metric)
    ax.set_title(f"BlockReduce performance ({metric})")
    if log_scale:
        ax.set_xscale("log")
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.4)

    if gaps:
        gap_text = "; ".join([f"gap {a}->{b}" for a, b in gaps])
        ax.text(0.02, 0.95, gap_text, transform=ax.transAxes, fontsize=8, va="top")

    output.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(output)
    plt.close(fig)


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(description="Plot BlockReduce benchmark results.")
    parser.add_argument("--csv", required=True, help="Path to benchmark CSV")
    parser.add_argument("--metric", choices=["mean_ms", "throughput_gbs"], default="mean_ms")
    parser.add_argument("--output", required=True, help="Output image path (png/svg)")
    parser.add_argument("--log-scale", action="store_true", help="Use log-scale for input sizes")
    args = parser.parse_args(argv)

    try:
        rows = load_rows(Path(args.csv), args.metric)
        plot_chart(rows, args.metric, Path(args.output), args.log_scale)
        return 0
    except Exception as exc:
        sys.stderr.write(f"Error: {exc}\n")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
