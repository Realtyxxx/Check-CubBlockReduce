#include <cmath>
#include <numeric>
#include <vector>

namespace {

auto VarianceFlag(const std::vector<double> &samples) -> bool {
  if (samples.empty())
    return false;
  double mean =
      std::accumulate(samples.begin(), samples.end(), 0.0) / static_cast<double>(samples.size());
  double acc = 0.0;
  for (double v : samples) {
    double d = v - mean;
    acc += d * d;
  }
  double stddev = std::sqrt(acc / static_cast<double>(samples.size()));
  return (mean != 0.0) ? (stddev / mean > 0.05) : false;
}

} // namespace

auto main() -> int {
  // High variance case should flag.
  if (!VarianceFlag({1.0, 1.0, 1.0, 1.0, 10.0}))
    return 1;
  // Low variance, near-constant values should not flag.
  if (VarianceFlag({5.0, 5.1, 5.05, 4.95, 5.0}))
    return 2;
  return 0;
}
