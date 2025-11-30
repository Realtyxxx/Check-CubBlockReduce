#include "../../src/bench/benchmark_runner.cuh"

#include <cuda_runtime.h>

#include <filesystem>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>

auto main() -> int {
  int device_count = 0;
  if (cudaGetDeviceCount(&device_count) != cudaSuccess || device_count == 0) {
    // Gracefully skip when no GPU is available in the test environment.
    return 0;
  }

  std::filesystem::path out_path =
      std::filesystem::temp_directory_path() / "blockreduce_cli_integration.csv";

  std::vector<std::string> args{"bench-blockreduce",
                                "--sizes",
                                "64,128",
                                "--algorithms",
                                "raking,raking_commutative,warp",
                                "--block-size",
                                "256",
                                "--warmup",
                                "1",
                                "--iters",
                                "3",
                                "--pattern",
                                "ones",
                                "--output",
                                out_path.string(),
                                "--throughput"};

  std::vector<char *> argv;
  argv.reserve(args.size());
  for (auto &a : args)
    argv.push_back(const_cast<char *>(a.c_str()));

  int status = blockreduce::run_blockreduce_benchmark(static_cast<int>(argv.size()), argv.data());
  if (status != 0)
    return status;

  std::ifstream ifs(out_path);
  if (!ifs.is_open())
    return 1;

  std::string header;
  std::getline(ifs, header);
  const std::string expected_header =
      "run_id,timestamp,algorithm,block_size,input_size,warmup_iters,measure_iters,data_pattern,"
      "mean_ms,median_ms,min_ms,max_ms,stddev_ms,throughput_gbs,variance_flag,device_name,"
      "sm_version,driver_version,notes";
  if (header != expected_header)
    return 2;

  std::size_t row_count = 0;
  std::string line;
  while (std::getline(ifs, line)) {
    if (line.empty())
      continue;
    ++row_count;
    std::stringstream ss(line);
    std::string field;
    std::size_t fields = 0;
    while (std::getline(ss, field, ','))
      ++fields;
    if (fields < 19)
      return 3; // expect all columns including throughput
  }

  // 2 sizes x 3 algorithms = 6 rows expected.
  if (row_count != 6)
    return 4;

  std::filesystem::remove(out_path);
  return 0;
}
