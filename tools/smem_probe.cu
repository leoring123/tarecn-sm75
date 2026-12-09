// Print CUTLASS conv SharedStorage size for every tile used by convolve.cu dispatch.
#include <cstdio>
#include <cstdint>
#include <type_traits>

#include <cutlass/conv/conv3d_problem_size.h>
#include <cutlass/conv/kernel/default_conv3d_fprop.h>
#include <cutlass/cutlass.h>
#include <cutlass/epilogue/thread/linear_combination.h>
#include <cutlass/gemm/threadblock/threadblock_swizzle.h>

template <bool Fp16Acc, int block_m, int block_n, int block_k, int warp_m, int warp_n, int stages>
struct Tile {
  using Element = cutlass::half_t;
  using Accumulator = std::conditional_t<Fp16Acc, cutlass::half_t, float>;
  using Layout = cutlass::layout::TensorNDHWC;
  using Output = cutlass::epilogue::thread::LinearCombination<cutlass::half_t, 8, Accumulator, float>;
  using Kernel = typename cutlass::conv::kernel::DefaultConv3dFprop<
      Element, Layout, Element, Layout, cutlass::half_t, Layout, Accumulator, cutlass::arch::OpClassTensorOp,
      cutlass::arch::Sm80, cutlass::gemm::GemmShape<block_m, block_n, block_k>,
      cutlass::gemm::GemmShape<warp_m, warp_n, block_k>, cutlass::gemm::GemmShape<16, 8, 16>, Output,
      cutlass::gemm::threadblock::GemmIdentityThreadblockSwizzle<8>, stages,
      cutlass::arch::OpMultiplyAdd, cutlass::conv::IteratorAlgorithm::kOptimized>::Kernel;
};

template <int bm, int bn, int bk, int wm, int wn, int st>
void show_fp16(const char* tag) {
  using T = Tile<false, bm, bn, bk, wm, wn, st>;
  printf("fp16 %-24s tile=%3dx%3dx%2d warp=%2dx%2d st=%d smem=%6zu threads=%d\n", tag, bm, bn, bk, wm, wn, st,
         sizeof(typename T::Kernel::SharedStorage), int(T::Kernel::kThreadCount));
}

int main() {
  show_fp16<32, 64, 32, 32, 32, 3>("small");
  show_fp16<64, 64, 32, 32, 32, 4>("m<=1024");
  show_fp16<64, 64, 32, 32, 32, 3>("k<64/wide");
  show_fp16<64, 128, 32, 64, 64, 3>("64x128");
  show_fp16<128, 128, 32, 64, 64, 3>("128x128 k32");
  show_fp16<128, 128, 64, 64, 64, 3>("128x128 k64");
  show_fp16<128, 256, 64, 64, 64, 3>("128x256 k64 FAILING");
  show_fp16<64, 256, 32, 64, 64, 3>("64x256");
  show_fp16<256, 128, 64, 64, 64, 3>("256x128");
  return 0;
}
