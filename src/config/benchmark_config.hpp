#pragma once

#include <cstdint>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace blockreduce {

struct BenchmarkConfig {
  std::vector<std::uint64_t> input_sizes{1000, 10000, 100000, 1000000};
  std::vector<std::string> algorithms{"raking", "raking_commutative", "warp"};
  int block_size{256};   // fixed to 256 threads for this benchmark
  int warmup_iters{5};   // from research defaults
  int measure_iters{50}; // from research defaults
  std::string data_pattern{"random"};
  bool include_throughput{false};
  bool log_scale{false};
  std::string output_path{"results/blockreduce.csv"};
};

inline auto ParseSizes(const std::string &csv_sizes) -> std::vector<std::uint64_t> {
  if (csv_sizes.empty())
    return {};
  std::vector<std::uint64_t> sizes;
  std::stringstream ss(csv_sizes);
  std::string token;
  while (std::getline(ss, token, ',')) {
    if (token.find('-') != std::string::npos) {
      throw std::invalid_argument("Invalid input size: " + token);
    }
    std::stringstream ts(token);
    std::uint64_t v = 0;
    ts >> v;
    if (ts.fail() || v == 0) {
      throw std::invalid_argument("Invalid input size: " + token);
    }
    sizes.push_back(v);
  }
  return sizes;
}

inline auto DefaultConfig() -> BenchmarkConfig {
  return BenchmarkConfig{};
}

} // namespace blockreduce
