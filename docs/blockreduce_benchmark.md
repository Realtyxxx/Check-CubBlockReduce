# BlockReduce Benchmark

## Run the benchmark

```bash
./bin/blockreduce_bench \
  --sizes 1024,4096,16384 \
  --algorithms raking,raking_commutative,warp \
  --block-size 256 \
  --warmup 5 \
  --iters 50 \
  --pattern random \
  --output results/blockreduce.csv \
  --throughput
```

- Defaults: warmup **5**, measured iterations **50**, data pattern **random** (use `--pattern ones` for deterministic runs).
- GPU required; the tool exits with a clear error if no CUDA device is available.
- Output directory is created automatically when needed.

## CSV schema and example row

Header (with throughput):  
`run_id,timestamp,algorithm,block_size,input_size,warmup_iters,measure_iters,data_pattern,mean_ms,median_ms,min_ms,max_ms,stddev_ms,throughput_gbs,variance_flag,device_name,sm_version,driver_version,notes`

Example row:
`0,2025-11-29T12:00:00,raking,256,1024,5,50,random,0.012345,0.012100,0.011900,0.013000,0.000400,34.567890,0,NVIDIA A100,8.0,12020,""`

## Notes

- Variance flag trips when relative stddev exceeds 5% of the mean.
- Single CSV contains all runs; one row per size/algorithm with metadata for plotting and reporting.
- Visualization: generate a chart from a saved CSV without rerunning benchmarks:

```bash
python tools/plot_blockreduce.py \
  --csv results/blockreduce.csv \
  --metric mean_ms \
  --output results/blockreduce.png \
  --log-scale
```

- The plot highlights the best algorithm per size (gold stars) and annotates gaps where input sizes jump significantly.

## Presets

- **Quick sanity** (fast): `--sizes 1024,4096 --warmup 3 --iters 10 --pattern ones`
- **Default balanced**: `--sizes 1024,4096,16384 --warmup 5 --iters 50 --pattern random`
- **Wide sweep**: `--sizes 1024,4096,16384,65536,262144 --warmup 8 --iters 75 --pattern random --throughput`

Choose presets based on time budget; wide sweeps provide better variance confidence at higher runtimes.

## Performance notes

- Default block size is **256** threads; kernels are tuned for this value. If experimenting with other values, keep occupancy above 50% and re-check variance.
- Allowed block sizes: 128, 256, 512 (set via `--block-size`). Avoid non-2^n values.
- Use `--throughput` for large sizes to compare GB/s directly; for small sizes, latency (mean_ms) is the better discriminator.
- Suggested tuning loop: run the **default balanced** preset twice to ensure variance <5%, then the **wide sweep** once and record best/median results per algorithm.
- A100 40GB (driver 12080) observations:
  - Best algo: **warp** across 1024–16384 (mean_ms ~0.0087–0.0090).
  - Variance: ~0.5–0.6% (stddev 0.0005–0.0006 ms), within 5% budget.
  - Throughput (1024): ~0.47 GB/s; scales linearly with size for this microkernel.
