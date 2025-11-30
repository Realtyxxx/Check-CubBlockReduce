#include "benchmark_runner.cuh"

auto main(int argc, char **argv) -> int {
  return blockreduce::run_blockreduce_benchmark(argc, argv);
}
