import sys
import tempfile
from pathlib import Path

from tools.report_blockreduce import load_rows, recommendations, variance_notes, write_report


SAMPLE_CSV = """run_id,timestamp,algorithm,block_size,input_size,warmup_iters,measure_iters,data_pattern,mean_ms,median_ms,min_ms,max_ms,stddev_ms,variance_flag,device_name,sm_version,driver_version,notes
0,2025-11-29T12:00:00,raking,256,64,5,50,random,0.020,0.020,0.019,0.021,0.0005,0,GPU,8.0,12020,""
1,2025-11-29T12:00:01,warp,256,256,5,50,random,0.015,0.015,0.014,0.016,0.0006,1,GPU,8.0,12020,""
2,2025-11-29T12:00:02,raking_commutative,256,2048,5,50,random,0.050,0.050,0.049,0.052,0.0006,0,GPU,8.0,12020,""
"""


def main() -> int:
    tmpdir = Path(tempfile.mkdtemp())
    csv_path = tmpdir / "sample.csv"
    csv_path.write_text(SAMPLE_CSV)

    rows = load_rows(csv_path)
    recs = recommendations(rows)
    if not any("warp" in r for r in recs):
        return 1

    notes = variance_notes(rows)
    if not any("variance" not in n for n in notes) and not notes:
        return 2
    if not any("size 256" in n for n in notes):
        return 3

    out_path = tmpdir / "report.md"
    write_report(rows, chart="results/blockreduce.png", output=out_path)
    content = out_path.read_text()
    expected_snippets = [
        "BlockReduce Benchmark Report",
        "Recommendations by size range",
        "variance",
        "Environment",
        "Methodology",
        "Chart: results/blockreduce.png",
    ]
    for snippet in expected_snippets:
        if snippet not in content:
            return 4

    return 0


if __name__ == "__main__":
    sys.exit(main())
