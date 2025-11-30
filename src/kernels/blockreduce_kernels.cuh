#pragma once

#include <cstdint>
#include <cub/block/block_reduce.cuh>
#include <cuda_runtime.h>

namespace blockreduce {

enum class AlgorithmKind : std::uint8_t { Raking, RakingCommutative, WarpReductions };

template <AlgorithmKind Algo> struct BlockReducePolicy;

template <> struct BlockReducePolicy<AlgorithmKind::Raking> {
  template <typename T, int BLOCK_THREADS>
  using Reduce = cub::BlockReduce<T, BLOCK_THREADS, cub::BLOCK_REDUCE_RAKING>;
};

template <> struct BlockReducePolicy<AlgorithmKind::RakingCommutative> {
  template <typename T, int BLOCK_THREADS>
  using Reduce = cub::BlockReduce<T, BLOCK_THREADS, cub::BLOCK_REDUCE_RAKING_COMMUTATIVE_ONLY>;
};

template <> struct BlockReducePolicy<AlgorithmKind::WarpReductions> {
  template <typename T, int BLOCK_THREADS>
  using Reduce = cub::BlockReduce<T, BLOCK_THREADS, cub::BLOCK_REDUCE_WARP_REDUCTIONS>;
};

template <AlgorithmKind Algo, int BLOCK_THREADS>
__global__ void BlockReduceSumKernel(const float *data, std::size_t n, float *out) {
  using BlockReduce = typename BlockReducePolicy<Algo>::template Reduce<float, BLOCK_THREADS>;
  __shared__ typename BlockReduce::TempStorage temp_storage;

  std::size_t idx = blockIdx.x * blockDim.x + threadIdx.x;
  float thread_data = (idx < n) ? data[idx] : 0.0f;
  float aggregate = BlockReduce(temp_storage).Sum(thread_data);

  if (threadIdx.x == 0) {
    out[blockIdx.x] = aggregate;
  }
}

} // namespace blockreduce
