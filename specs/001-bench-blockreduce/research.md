# Research: BlockReduce Benchmark Comparison

**Date**: 2025-11-29

## Decisions

### Benchmark Timing Methodology
- **Decision**: Use GPU-side timing via CUDA events with warm-up iterations excluded; measure multiple runs and report mean, median, min, max, and standard deviation.
- **Rationale**: CUDA events provide device-side timing accuracy; warm-ups remove first-use overhead; multiple statistics expose variance.
- **Alternatives considered**: Host-side timers (rejected: less accurate for GPU kernels); single-run timing (rejected: too noisy).

### Warm-up and Iteration Counts
- **Decision**: Default warm-up = 5 iterations; measured iterations = 50 for typical sizes, adjustable via CLI.
- **Rationale**: Warm-ups stabilize caches/driver; 50 iterations balances stability and runtime; configurability supports very small/large sizes.
- **Alternatives considered**: No warm-up (rejected: initialization noise); >100 iterations (rejected: longer runs without proportional variance reduction).

### Data Patterns
- **Decision**: Default input values = uniform random across full range; allow deterministic pattern (all ones) via flag for reproducibility checks.
- **Rationale**: Random data better reflects real workloads; deterministic option aids debugging and variance diagnosis.
- **Alternatives considered**: Only deterministic (rejected: less realistic); multiple pattern types (rejected for initial scope complexity).

### Variance Handling and Reporting
- **Decision**: Flag variance >5% relative standard deviation; include variance column in CSV and note flagged runs in report.
- **Rationale**: Aligns with success criteria; keeps users aware when results are unstable.
- **Alternatives considered**: Ignore variance (rejected: hides instability); fail runs on high variance (rejected: too strict for exploratory benchmarking).

### CSV Schema
- **Decision**: Columns: run_id, timestamp, algorithm, block_size, input_size, warmup_iters, measure_iters, data_pattern, mean_ms, median_ms, min_ms, max_ms, stddev_ms, throughput_gbs (optional), variance_flag, device_name, sm_version, driver_version, notes.
- **Rationale**: Captures configuration, performance stats, environment, and a variance flag in a single table; supports plotting and filtering.
- **Alternatives considered**: Minimal columns (rejected: loses reproducibility); split files (rejected: more handling complexity).

### Visualization Defaults
- **Decision**: Primary chart = line chart of mean_ms (or throughput) vs input_size per algorithm; highlight best performer per size bucket; allow log-scale option for size axis.
- **Rationale**: Line chart suits continuous sizes; best-performer highlight accelerates interpretation; log-scale helps wide ranges.
- **Alternatives considered**: Bar chart only (rejected: less informative across many sizes); scatter only (rejected: harder to read per algorithm trends).

### Environment Metadata
- **Decision**: Capture device name, SM version, driver/runtime versions in metadata columns; include in report header.
- **Rationale**: Results are hardware-dependent; metadata is required for reproducibility and comparison.
- **Alternatives considered**: Omit metadata (rejected: hampers reproducibility).
