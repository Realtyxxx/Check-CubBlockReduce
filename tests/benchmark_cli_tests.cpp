#include "../src/io/csv_writer.hpp"

#include <sstream>
#include <string>

// Baseline harness placeholder; integrate with chosen test framework later.
auto main() -> int {
  std::stringstream ss;
  blockreduce::WriteCsvHeader(ss, /*include_throughput=*/true);
  const std::string expected_prefix =
      "run_id,timestamp,algorithm,block_size,input_size,warmup_iters,measure_iters,";
  if (ss.str().rfind(expected_prefix, 0) != 0) {
    return 1; // header did not match expected shape
  }
  return 0;
}
