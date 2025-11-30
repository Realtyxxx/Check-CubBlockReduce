# Data Model: BlockReduce Benchmark Comparison

## Entities

### Benchmark Configuration
- **Fields**: input_sizes (list), algorithms (list of identifiers), block_size, warmup_iters, measure_iters, data_pattern, trials/run_id seed, output_path, chart_options (scale type), report_options.
- **Relationships**: Produces multiple Measurement Results; consumed by visualization and report generation.
- **Rules**: All sizes >0; warmup_iters >=0; measure_iters >=1; algorithms must include the three BlockReduce variants; data_pattern limited to {random, ones}.

### Measurement Result
- **Fields**: run_id, timestamp, algorithm, block_size, input_size, warmup_iters, measure_iters, data_pattern, mean_ms, median_ms, min_ms, max_ms, stddev_ms, throughput_gbs (optional), variance_flag, device_name, sm_version, driver_version, notes.
- **Relationships**: Generated from one Benchmark Configuration; aggregated into Visualization Artifact and Recommendation Report.
- **Rules**: Variance_flag true when relative stddev >5%; throughput_gbs derived when data size known.

### Visualization Artifact
- **Fields**: source_csv_path, chart_path, metric (mean_ms or throughput), scale (linear/log), highlight_best_per_bucket (bool), generation_timestamp.
- **Relationships**: Derived from Measurement Results; referenced in Report.
- **Rules**: Must annotate missing ranges and best-performer per bucket.

### Recommendation Report
- **Fields**: source_csv_path, chart_path, summary_text, recommended_algorithms_by_size, variance_notes, environment_notes, generation_timestamp.
- **Relationships**: Synthesizes Measurement Results and Visualization Artifact.
- **Rules**: Must include assumptions and call out high-variance ranges.
