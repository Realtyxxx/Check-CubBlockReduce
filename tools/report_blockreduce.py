#!/usr/bin/env python3
"""
Generate a recommendation report from BlockReduce benchmark results.

Reads a benchmark CSV (and optional chart image path) and writes a markdown
report summarizing methodology, environment, variance notes, and recommended
algorithm per size range based on mean latency.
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


def load_rows(csv_path: Path) -> List[Dict[str, str]]:
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV not found: {csv_path}")
    with csv_path.open(newline="") as f:
        reader = csv.DictReader(f)
        missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
        rows = list(reader)
    if not rows:
        raise ValueError("CSV contains no data rows")
    return rows


def bucket_ranges(sizes: Iterable[int]) -> List[Tuple[int, int]]:
    """Group sizes into ranges, splitting when the next size jumps by >4x."""
    sorted_sizes = sorted(set(sizes))
    if not sorted_sizes:
        return []
    ranges: List[Tuple[int, int]] = []
    start = sorted_sizes[0]
    prev = start
    for nxt in sorted_sizes[1:]:
        if nxt > prev * 4:
            ranges.append((start, prev))
            start = nxt
        prev = nxt
    ranges.append((start, prev))
    return ranges


def best_by_size(rows: Iterable[Dict[str, str]]) -> Dict[int, Tuple[str, float]]:
    best: Dict[int, Tuple[str, float]] = {}
    for row in rows:
        size = int(float(row["input_size"]))
        mean = float(row["mean_ms"])
        if math.isnan(mean) or math.isinf(mean):
            continue
        cur = best.get(size)
        if cur is None or mean < cur[1]:
            best[size] = (row["algorithm"], mean)
    return best


def recommendations(rows: List[Dict[str, str]]) -> List[str]:
    best = best_by_size(rows)
    ranges = bucket_ranges(size for size in best.keys())
    recs: List[str] = []
    for lo, hi in ranges:
        # choose best algorithm across sizes in this range.
        algo = None
        mean = None
        for size, (candidate_algo, candidate_mean) in best.items():
            if size < lo or size > hi:
                continue
            if mean is None or candidate_mean < mean:
                mean = candidate_mean
                algo = candidate_algo
        if algo is None or mean is None:
            continue
        label = f"{lo}" if lo == hi else f"{lo}-{hi}"
        recs.append(f"- {label}: prefer **{algo}** (mean_ms≈{mean:.4f})")
    return recs


def variance_notes(rows: List[Dict[str, str]]) -> List[str]:
    flagged = []
    for row in rows:
        if str(row["variance_flag"]) not in {"1", "true", "True"}:
            continue
        size = int(float(row["input_size"]))
        algo = row["algorithm"]
        stddev = float(row["stddev_ms"])
        mean = float(row["mean_ms"])
        flagged.append(f"- size {size}, {algo}: stddev={stddev:.4f} ms (mean={mean:.4f})")
    return flagged


def write_report(rows: List[Dict[str, str]], chart: str, output: Path) -> None:
    first = rows[0]
    env = f"{first['device_name']} (SM {first['sm_version']}, driver {first['driver_version']})"
    warmup = first["warmup_iters"]
    measure = first["measure_iters"]
    data_pattern = first["data_pattern"]
    algos = sorted({r["algorithm"] for r in rows})

    lines: List[str] = []
    lines.append("# BlockReduce Benchmark Report")
    lines.append("")
    lines.append("## Recommendations by size range")
    recs = recommendations(rows)
    if recs:
        lines.extend(recs)
    else:
        lines.append("- No recommendations available (no data).")

    lines.append("")
    lines.append("## variance notes")
    notes = variance_notes(rows)
    if notes:
        lines.extend(notes)
    else:
        lines.append("- No high-variance runs flagged.")

    lines.append("")
    lines.append("## Environment")
    lines.append(f"- Device: {env}")
    lines.append(f"- Block size: {first['block_size']}")

    lines.append("")
    lines.append("## Methodology")
    lines.append(f"- Warm-up iterations: {warmup}")
    lines.append(f"- Measured iterations: {measure}")
    lines.append(f"- Data pattern: {data_pattern}")
    lines.append(f"- Algorithms tested: {', '.join(algos)}")
    if chart:
        lines.append(f"- Chart: {chart}")

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines))


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(description="Generate BlockReduce benchmark report.")
    parser.add_argument("--csv", required=True, help="Path to benchmark CSV")
    parser.add_argument("--chart", help="Path to chart image to reference in the report")
    parser.add_argument(
        "--output", default="docs/blockreduce_report.md", help="Output markdown path"
    )
    args = parser.parse_args(argv)

    try:
        rows = load_rows(Path(args.csv))
        write_report(rows, args.chart or "", Path(args.output))
        return 0
    except Exception as exc:
        sys.stderr.write(f"Error: {exc}\n")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
