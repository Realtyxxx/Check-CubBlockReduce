#pragma once

#include <cmath>
#include <cstdint>
#include <iomanip>
#include <ostream>
#include <sstream>
#include <string>

namespace blockreduce {

struct MeasurementRow {
  std::uint64_t run_id{};
  std::string timestamp;
  std::string algorithm;
  int block_size{};
  std::uint64_t input_size{};
  int warmup_iters{};
  int measure_iters{};
  std::string data_pattern;
  double mean_ms{};
  double median_ms{};
  double min_ms{};
  double max_ms{};
  double stddev_ms{};
  bool has_throughput{false};
  double throughput_gbs{};
  bool variance_flag{false};
  std::string device_name;
  std::string sm_version;
  std::string driver_version;
  std::string notes;
};

inline void WriteCsvHeader(std::ostream &os, bool include_throughput) {
  os << "run_id,timestamp,algorithm,block_size,input_size,warmup_iters,measure_iters,";
  os << "data_pattern,mean_ms,median_ms,min_ms,max_ms,stddev_ms";
  if (include_throughput) {
    os << ",throughput_gbs";
  }
  os << ",variance_flag,device_name,sm_version,driver_version,notes\n";
}

inline void WriteCsvRow(std::ostream &os, const MeasurementRow &row) {
  os << row.run_id << ',' << row.timestamp << ',' << row.algorithm << ',';
  os << row.block_size << ',' << row.input_size << ',' << row.warmup_iters << ','
     << row.measure_iters << ',' << row.data_pattern << ',';

  auto fmt = [&](double v) {
    if (std::isnan(v))
      return std::string("nan");
    if (std::isinf(v))
      return std::string(v < 0 ? "-inf" : "inf");
    std::ostringstream ss;
    ss << std::fixed << std::setprecision(6) << v;
    return ss.str();
  };

  os << fmt(row.mean_ms) << ',' << fmt(row.median_ms) << ',' << fmt(row.min_ms) << ','
     << fmt(row.max_ms) << ',' << fmt(row.stddev_ms);

  if (row.has_throughput) {
    os << ',' << fmt(row.throughput_gbs);
  }

  os << ',' << (row.variance_flag ? 1 : 0) << ',' << row.device_name << ',' << row.sm_version << ','
     << row.driver_version << ',' << '"' << row.notes << '"' << '\n';
}

} // namespace blockreduce
