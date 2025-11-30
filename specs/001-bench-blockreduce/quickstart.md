# Quickstart: BlockReduce Benchmark Comparison

## Run Benchmarks

```bash
bench-blockreduce \
  --sizes 1e3,1e4,1e5,1e6 \
  --algorithms all \
  --warmup 5 \
  --iters 50 \
  --pattern random \
  --output results/blockreduce.csv
```

## Generate Visualization

Use the CSV to plot mean_ms (or throughput) vs input_size, highlighting best performer per size bucket. Support log-scale for wide ranges.

## Produce Report

Create a report summarizing methodology, best algorithms per size range, variance flags, and environment metadata using the CSV and generated chart.

```bash
python tools/report_blockreduce.py \
  --csv results/blockreduce.csv \
  --chart results/blockreduce.png \
  --output docs/blockreduce_report.md
```

## End-to-end check (default path)
1) Run the **default balanced** benchmark preset to produce `results/blockreduce.csv`.  
2) Generate the plot with `tools/plot_blockreduce.py` to `results/blockreduce.png`.  
3) Generate the report with `tools/report_blockreduce.py`.  
4) Open the report and confirm: CSV header present, plot referenced, recommendations and variance notes populated.

## Validation

- Verify CSV headers and data rows exist for each size/algorithm combination.
- Confirm variance_flag triggers when relative stddev >5%.
- Ensure chart and report reference the same CSV and note missing ranges if data is incomplete.
