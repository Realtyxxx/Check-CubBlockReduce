#pragma once

#include <cuda_runtime.h>

#include <stdexcept>
#include <string>

namespace blockreduce {

inline void CudaCheck(cudaError_t status, const char *msg) {
  if (status != cudaSuccess) {
    throw std::runtime_error(std::string(msg) + ": " + cudaGetErrorString(status));
  }
}

class CudaEventTimer {
public:
  CudaEventTimer() {
    CudaCheck(cudaEventCreate(&start_), "Failed to create start event");
    CudaCheck(cudaEventCreate(&stop_), "Failed to create stop event");
  }

  ~CudaEventTimer() {
    cudaEventDestroy(start_);
    cudaEventDestroy(stop_);
  }

  void Start(cudaStream_t stream = nullptr) {
    CudaCheck(cudaEventRecord(start_, stream), "Failed to record start event");
  }

  auto Stop(cudaStream_t stream = nullptr) -> float {
    CudaCheck(cudaEventRecord(stop_, stream), "Failed to record stop event");
    CudaCheck(cudaEventSynchronize(stop_), "Failed to synchronize stop event");
    float ms = 0.0f;
    CudaCheck(cudaEventElapsedTime(&ms, start_, stop_), "Failed to compute elapsed time");
    return ms;
  }

private:
  cudaEvent_t start_{};
  cudaEvent_t stop_{};
};

} // namespace blockreduce
