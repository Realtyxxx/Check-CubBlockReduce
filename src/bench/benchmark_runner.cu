#include "benchmark_runner.cuh"

#include "../config/benchmark_config.hpp"
#include "../io/csv_writer.hpp"
#include "../kernels/blockreduce_kernels.cuh"
#include "../utils/timing.hpp"

#include <cuda_runtime.h>

#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>

namespace blockreduce {

namespace {

using Clock = std::chrono::system_clock;

auto NowIso() -> std::string {
  auto now = Clock::now();
  std::time_t t = Clock::to_time_t(now);
  std::array<char, 32> buf{};
  std::strftime(buf.data(), buf.size(), "%Y-%m-%dT%H:%M:%S", std::localtime(&t));
  return {buf.data()};
}

auto ParseAlgo(const std::string &name) -> AlgorithmKind {
  static const std::map<std::string, AlgorithmKind> kMap{
      {"raking", AlgorithmKind::Raking},
      {"raking_commutative", AlgorithmKind::RakingCommutative},
      {"warp", AlgorithmKind::WarpReductions}};
  auto it = kMap.find(name);
  if (it == kMap.end())
    throw std::invalid_argument("Unknown algorithm: " + name);
  return it->second;
}

auto SplitCSV(const std::string &s) -> std::vector<std::string> {
  std::vector<std::string> out;
  std::stringstream ss(s);
  std::string tok;
  while (std::getline(ss, tok, ',')) {
    if (!tok.empty())
      out.push_back(tok);
  }
  return out;
}

void GenerateData(std::vector<float> &h, const BenchmarkConfig &cfg, std::mt19937 &rng) {
  if (cfg.data_pattern == "ones") {
    std::fill(h.begin(), h.end(), 1.0f);
  } else {
    if (cfg.data_pattern != "random") {
      throw std::invalid_argument("Unsupported data pattern: " + cfg.data_pattern);
    }
    std::uniform_real_distribution<float> dist(0.0f, 1.0f);
    for (auto &v : h)
      v = dist(rng);
  }
}

auto ComputeStddev(const std::vector<double> &samples, double mean) -> double {
  double acc = 0.0;
  for (double v : samples) {
    double d = v - mean;
    acc += d * d;
  }
  return std::sqrt(acc / static_cast<double>(samples.size()));
}

template <AlgorithmKind Algo, int BlockThreads>
void RunAlgorithm(const float *d_in, std::size_t n, cudaStream_t stream,
                  std::vector<double> &samples_ms) {
  constexpr int block = BlockThreads;
  int grid = static_cast<int>((n + block - 1) / block);
  std::vector<float> h_partial(grid);
  float *d_partial = nullptr;
  CudaCheck(cudaMalloc(&d_partial, grid * sizeof(float)), "alloc partial");

  CudaEventTimer timer;
  timer.Start(stream);
  BlockReduceSumKernel<Algo, block><<<grid, block, 0, stream>>>(d_in, n, d_partial);
  CudaCheck(cudaGetLastError(), "kernel launch");
  float ms = timer.Stop(stream);
  samples_ms.push_back(ms);

  CudaCheck(cudaFree(d_partial), "free partial");
}

template <AlgorithmKind Algo>
void DispatchAlgorithm(const float *d_in, std::size_t n, cudaStream_t stream, int block_threads,
                       std::vector<double> &samples_ms) {
  switch (block_threads) {
  case 128:
    RunAlgorithm<Algo, 128>(d_in, n, stream, samples_ms);
    break;
  case 256:
    RunAlgorithm<Algo, 256>(d_in, n, stream, samples_ms);
    break;
  case 512:
    RunAlgorithm<Algo, 512>(d_in, n, stream, samples_ms);
    break;
  default:
    throw std::logic_error("Unsupported block size at launch");
  }
}

} // namespace

auto run_blockreduce_benchmark(int argc, char **argv) -> int {
  BenchmarkConfig cfg = DefaultConfig();

  try {
    for (int i = 1; i < argc; ++i) {
      std::string arg = argv[i];
      auto eat = [&](const std::string &flag) -> std::string {
        if (arg.rfind(flag, 0) == 0) {
          auto pos = arg.find('=');
          if (pos != std::string::npos)
            return arg.substr(pos + 1);
          if (i + 1 < argc)
            return {argv[++i]};
        }
        return {};
      };
      if (auto v = eat("--sizes"); !v.empty())
        cfg.input_sizes = ParseSizes(v);
      else if (auto v = eat("--algorithms"); !v.empty())
        cfg.algorithms = SplitCSV(v);
      else if (auto v = eat("--block-size"); !v.empty())
        cfg.block_size = std::stoi(v);
      else if (auto v = eat("--warmup"); !v.empty())
        cfg.warmup_iters = std::stoi(v);
      else if (auto v = eat("--iters"); !v.empty())
        cfg.measure_iters = std::stoi(v);
      else if (auto v = eat("--pattern"); !v.empty())
        cfg.data_pattern = v;
      else if (auto v = eat("--output"); !v.empty())
        cfg.output_path = v;
      else if (arg == "--throughput")
        cfg.include_throughput = true;
      else if (arg == "--log-scale")
        cfg.log_scale = true;
      else if (arg == "--help") {
        std::cout
            << "Usage: --sizes <csv> --algorithms <csv> [--block-size N] [--warmup N] [--iters N]"
               " [--pattern random|ones] [--output path] [--throughput] [--log-scale]\n";
        return 0;
      }
    }

    const std::vector<int> allowed_blocks{128, 256, 512};
    if (std::find(allowed_blocks.begin(), allowed_blocks.end(), cfg.block_size) ==
        allowed_blocks.end()) {
      throw std::invalid_argument("Unsupported block_size=" + std::to_string(cfg.block_size) +
                                  "; allowed: 128, 256, 512");
    }
    if (cfg.input_sizes.empty()) {
      throw std::invalid_argument("No input sizes specified; use --sizes to provide a CSV list");
    }
    if (cfg.algorithms.empty()) {
      throw std::invalid_argument(
          "No algorithms specified; use --algorithms to provide a CSV list");
    }

    const bool allow_no_gpu = std::getenv("BLOCKREDUCE_ALLOW_NO_GPU") != nullptr;

    int device_count = 0;
    if (cudaGetDeviceCount(&device_count) != cudaSuccess || device_count == 0) {
      if (allow_no_gpu) {
        std::cerr
            << "Warning: No CUDA device available; skipping run (BLOCKREDUCE_ALLOW_NO_GPU set)\n";
        return 0;
      }
      throw std::runtime_error("No CUDA device available");
    }

    std::filesystem::path out_path(cfg.output_path);
    if (out_path.has_parent_path()) {
      std::error_code ec;
      std::filesystem::create_directories(out_path.parent_path(), ec);
    }
    std::ofstream ofs(cfg.output_path);
    if (!ofs.is_open()) {
      throw std::runtime_error("Failed to open output path: " + cfg.output_path);
    }

    WriteCsvHeader(ofs, cfg.include_throughput);

    std::mt19937 rng{1234};
    std::string device_name{"unknown"};
    std::string sm_version{"unknown"};
    std::string driver_version{"unknown"};
    cudaDeviceProp prop{};
    if (cudaGetDeviceProperties(&prop, 0) == cudaSuccess) {
      device_name = prop.name;
      sm_version = std::to_string(prop.major) + "." + std::to_string(prop.minor);
    }
    int drv = 0;
    if (cudaDriverGetVersion(&drv) == cudaSuccess)
      driver_version = std::to_string(drv);

    std::uint64_t run_counter = 0;
    for (const auto size : cfg.input_sizes) {
      std::vector<float> h_data(size);
      GenerateData(h_data, cfg, rng);
      float *d_data = nullptr;
      CudaCheck(cudaMalloc(&d_data, size * sizeof(float)), "alloc input");
      CudaCheck(cudaMemcpy(d_data, h_data.data(), size * sizeof(float), cudaMemcpyHostToDevice),
                "copy input");

      for (const auto &algo_name : cfg.algorithms) {
        AlgorithmKind algo = ParseAlgo(algo_name);
        // Warmup
        for (int i = 0; i < cfg.warmup_iters; ++i) {
          std::vector<double> scratch;
          switch (algo) {
          case AlgorithmKind::Raking:
            DispatchAlgorithm<AlgorithmKind::Raking>(d_data, size, nullptr, cfg.block_size,
                                                     scratch);
            break;
          case AlgorithmKind::RakingCommutative:
            DispatchAlgorithm<AlgorithmKind::RakingCommutative>(d_data, size, nullptr,
                                                                cfg.block_size, scratch);
            break;
          case AlgorithmKind::WarpReductions:
            DispatchAlgorithm<AlgorithmKind::WarpReductions>(d_data, size, nullptr, cfg.block_size,
                                                             scratch);
            break;
          }
        }

        std::vector<double> samples_ms;
        samples_ms.reserve(cfg.measure_iters);
        for (int i = 0; i < cfg.measure_iters; ++i) {
          switch (algo) {
          case AlgorithmKind::Raking:
            DispatchAlgorithm<AlgorithmKind::Raking>(d_data, size, nullptr, cfg.block_size,
                                                     samples_ms);
            break;
          case AlgorithmKind::RakingCommutative:
            DispatchAlgorithm<AlgorithmKind::RakingCommutative>(d_data, size, nullptr,
                                                                cfg.block_size, samples_ms);
            break;
          case AlgorithmKind::WarpReductions:
            DispatchAlgorithm<AlgorithmKind::WarpReductions>(d_data, size, nullptr, cfg.block_size,
                                                             samples_ms);
            break;
          }
        }

        double mean = std::accumulate(samples_ms.begin(), samples_ms.end(), 0.0) /
                      static_cast<double>(samples_ms.size());
        std::vector<double> sorted = samples_ms;
        std::sort(sorted.begin(), sorted.end());
        double median = sorted[sorted.size() / 2];
        double min_v = sorted.front();
        double max_v = sorted.back();
        double stddev = ComputeStddev(samples_ms, mean);
        bool variance_flag = (mean != 0.0) ? (stddev / mean > 0.05) : false;

        MeasurementRow row{};
        row.run_id = run_counter++;
        row.timestamp = NowIso();
        row.algorithm = algo_name;
        row.block_size = cfg.block_size;
        row.input_size = size;
        row.warmup_iters = cfg.warmup_iters;
        row.measure_iters = cfg.measure_iters;
        row.data_pattern = cfg.data_pattern;
        row.mean_ms = mean;
        row.median_ms = median;
        row.min_ms = min_v;
        row.max_ms = max_v;
        row.stddev_ms = stddev;
        row.variance_flag = variance_flag;
        row.device_name = device_name;
        row.sm_version = sm_version;
        row.driver_version = driver_version;
        row.notes = "";
        row.has_throughput = cfg.include_throughput;
        if (cfg.include_throughput && mean > 0.0) {
          double bytes = static_cast<double>(size) * sizeof(float);
          // ms to seconds, bytes to GB.
          row.throughput_gbs = (bytes / (mean / 1000.0)) / 1e9;
        } else if (cfg.include_throughput) {
          row.throughput_gbs = 0.0;
        }

        WriteCsvRow(ofs, row);
      }

      CudaCheck(cudaFree(d_data), "free input");
    }

    return 0;
  } catch (const std::exception &ex) {
    std::cerr << "Error: " << ex.what() << "\n";
    return 1;
  }
}

} // namespace blockreduce
