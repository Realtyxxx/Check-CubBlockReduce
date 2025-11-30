#include "../src/bench/benchmark_runner.cuh"

#include <array>
#include <cstdlib>

// Ensures the runner exits cleanly when GPU is unavailable and the bypass env is set.
auto main() -> int {
  // Force skip path regardless of actual GPU availability.
  setenv("BLOCKREDUCE_ALLOW_NO_GPU", "1", 1);
  const std::array<const char *, 15> argv_raw = {{
      "bench-blockreduce",
      "--sizes",
      "64",
      "--algorithms",
      "raking",
      "--block-size",
      "256",
      "--warmup",
      "1",
      "--iters",
      "1",
      "--pattern",
      "ones",
      "--output",
      "noop.csv",
  }};
  int argc = static_cast<int>(argv_raw.size());
  return blockreduce::run_blockreduce_benchmark(argc, const_cast<char **>(argv_raw.data()));
}
