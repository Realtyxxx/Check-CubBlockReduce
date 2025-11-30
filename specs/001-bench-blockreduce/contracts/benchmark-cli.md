# Contract: Benchmark CLI

## Command

`bench-blockreduce --sizes <list> --algorithms <list> --block-size <int> --warmup <int> --iters <int> --pattern <random|ones> --output <csv_path> [--throughput] [--log-scale]`

## Inputs

- `sizes` (required): Comma-separated input sizes (integers >0).
- `algorithms` (required): Comma-separated identifiers for the three BlockReduce variants; defaults to all if omitted.
- `block-size` (optional): Threads per block; defaults to tuned value per algorithm.
- `warmup` (optional): Warm-up iterations; default 5.
- `iters` (optional): Measured iterations; default 50.
- `pattern` (optional): Data pattern, `random` (default) or `ones`.
- `output` (required): CSV output path.
- `throughput` (flag): Also compute throughput_gbs column when data size known.
- `log-scale` (flag): Use log scale for visualization generation (metadata only).

## Outputs

- CSV file with headers: run_id, timestamp, algorithm, block_size, input_size, warmup_iters, measure_iters, data_pattern, mean_ms, median_ms, min_ms, max_ms, stddev_ms, throughput_gbs (optional), variance_flag, device_name, sm_version, driver_version, notes.
- Exit code 0 on success; nonzero with stderr message on failure (e.g., invalid args, GPU unavailable).

## Error Cases

- Invalid size/iteration values → exit nonzero, message indicates parameter issue.
- GPU not detected or permissions denied → exit nonzero, message indicates environment problem.
- Output path unwritable → exit nonzero, message indicates filesystem issue.
