import sys
import tempfile
from pathlib import Path

from tools.plot_blockreduce import best_by_size, load_rows, missing_ranges, plot_chart


SAMPLE_CSV = """run_id,timestamp,algorithm,block_size,input_size,warmup_iters,measure_iters,data_pattern,mean_ms,median_ms,min_ms,max_ms,stddev_ms,throughput_gbs,variance_flag,device_name,sm_version,driver_version,notes
0,2025-11-29T12:00:00,raking,256,64,5,50,random,0.020,0.020,0.019,0.021,0.0005,12.5,0,GPU,8.0,12020,""
1,2025-11-29T12:00:01,warp,256,64,5,50,random,0.010,0.010,0.009,0.011,0.0004,25.0,0,GPU,8.0,12020,""
2,2025-11-29T12:00:02,raking_commutative,256,1024,5,50,random,0.050,0.050,0.049,0.052,0.0006,30.0,0,GPU,8.0,12020,""
"""


def main() -> int:
    tmpdir = Path(tempfile.mkdtemp())
    csv_path = tmpdir / "sample.csv"
    csv_path.write_text(SAMPLE_CSV)

    rows = load_rows(csv_path, "mean_ms")
    if len(rows) != 3:
        return 1
    # throughput column present; should load without error when requested.
    load_rows(csv_path, "throughput_gbs")

    best = best_by_size(rows, "mean_ms")
    if best.get(64) != "warp":
        return 2

    gaps = missing_ranges([int(r["input_size"]) for r in rows])
    if (64, 1024) not in gaps:
        return 3

    output = tmpdir / "chart.png"
    try:
        plot_chart(rows, "mean_ms", output, log_scale=True)
    except RuntimeError as exc:
        # Allow environments without matplotlib to pass gracefully.
        if "matplotlib" in str(exc):
            return 0
        raise

    if not output.exists() or output.stat().st_size == 0:
        return 4

    return 0


if __name__ == "__main__":
    sys.exit(main())
