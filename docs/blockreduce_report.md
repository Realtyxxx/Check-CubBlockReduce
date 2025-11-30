# BlockReduce Benchmark Report

## Recommendations by size range
- 1024-16384: prefer **warp** (mean_ms≈0.0087)

## variance notes
- size 1024, raking: stddev=0.0005 ms (mean=0.0088)
- size 1024, raking_commutative: stddev=0.0005 ms (mean=0.0088)
- size 1024, warp: stddev=0.0005 ms (mean=0.0087)
- size 4096, raking: stddev=0.0005 ms (mean=0.0088)
- size 4096, raking_commutative: stddev=0.0005 ms (mean=0.0089)
- size 4096, warp: stddev=0.0005 ms (mean=0.0088)
- size 16384, raking: stddev=0.0005 ms (mean=0.0090)
- size 16384, raking_commutative: stddev=0.0005 ms (mean=0.0090)
- size 16384, warp: stddev=0.0005 ms (mean=0.0089)

## Environment
- Device: NVIDIA A100-PCIE-40GB (SM 8.0, driver 12080)
- Block size: 256

## Methodology
- Warm-up iterations: 5
- Measured iterations: 50
- Data pattern: random
- Algorithms tested: raking, raking_commutative, warp
- Chart: results/blockreduce.png