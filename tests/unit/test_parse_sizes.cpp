#include "../src/config/benchmark_config.hpp"

auto main() -> int {
  try {
    using blockreduce::ParseSizes;
    // Valid sizes parse correctly.
    auto sizes = ParseSizes("1,2,4096");
    if (sizes.size() != 3 || sizes[0] != 1 || sizes[2] != 4096)
      return 1;

    // Zero or negative should throw.
    bool threw_zero = false;
    try {
      ParseSizes("0");
    } catch (const std::invalid_argument &) {
      threw_zero = true;
    }
    if (!threw_zero)
      return 2;

    bool threw_negative = false;
    try {
      ParseSizes("-1");
    } catch (const std::invalid_argument &) {
      threw_negative = true;
    }
    if (!threw_negative)
      return 3;

    return 0;
  } catch (const std::exception &) {
    return 99;
  }
}
