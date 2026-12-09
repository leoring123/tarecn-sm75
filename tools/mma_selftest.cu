// Self-test: verify sm_75 mma decompositions against CPU reference.
#include <cuda_runtime.h>
#include <cuda_bf16.h>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>

__device__ __forceinline__ void mma_s8_m8n8k16(int& d0, int& d1, std::uint32_t a, std::uint32_t b) {
  asm volatile("mma.sync.aligned.m8n8k16.row.col.s32.s8.s8.s32 {%0,%1}, {%2}, {%3}, {%0,%1};"
               : "+r"(d0), "+r"(d1) : "r"(a), "r"(b));
}

__device__ __forceinline__ void mma_s8_m16n8k32(int (&d)[4], const std::uint32_t (&a)[4],
                                                std::uint32_t b0, std::uint32_t b1) {
  // sm_75 decomposition: 2 (M halves) x 2 (K halves) of m8n8k16
  mma_s8_m8n8k16(d[0], d[1], a[0], b0);
  mma_s8_m8n8k16(d[0], d[1], a[2], b1);
  mma_s8_m8n8k16(d[2], d[3], a[1], b0);
  mma_s8_m8n8k16(d[2], d[3], a[3], b1);
}

__device__ __forceinline__ std::uint32_t bf16x2_to_f16x2(std::uint32_t v) {
  const float lo = __uint_as_float((v & 0xFFFFu) << 16);
  const float hi = __uint_as_float(v & 0xFFFF0000u);
  const __half2 h = __floats2half2_rn(lo, hi);
  return *reinterpret_cast<const std::uint32_t*>(&h);
}

__device__ __forceinline__ void mma_bf16_k16(float (&d)[4], const std::uint32_t (&a)[4],
                                             std::uint32_t b0, std::uint32_t b1) {
  asm volatile("mma.sync.aligned.m16n8k8.row.col.f32.f16.f16.f32 {%0,%1,%2,%3}, {%4,%5}, {%6}, {%0,%1,%2,%3};"
               : "+f"(d[0]), "+f"(d[1]), "+f"(d[2]), "+f"(d[3])
               : "r"(bf16x2_to_f16x2(a[0])), "r"(bf16x2_to_f16x2(a[1])), "r"(bf16x2_to_f16x2(b0)));
  asm volatile("mma.sync.aligned.m16n8k8.row.col.f32.f16.f16.f32 {%0,%1,%2,%3}, {%4,%5}, {%6}, {%0,%1,%2,%3};"
               : "+f"(d[0]), "+f"(d[1]), "+f"(d[2]), "+f"(d[3])
               : "r"(bf16x2_to_f16x2(a[2])), "r"(bf16x2_to_f16x2(a[3])), "r"(bf16x2_to_f16x2(b1)));
}

__device__ std::uint32_t pack4(const signed char* p) {
  std::uint32_t v;
  memcpy(&v, p, 4);
  return v;
}

// A[16][32] int8 row-major, B[32][8] int8 row-major(col index n)
__global__ void kern_s8(const signed char* A, const signed char* B, int* C) {
  const int lane = threadIdx.x & 31;
  const int gid = lane >> 2, t4 = lane & 3;
  std::uint32_t a[4];
  a[0] = pack4(&A[gid * 32 + 4 * t4]);
  a[1] = pack4(&A[(gid + 8) * 32 + 4 * t4]);
  a[2] = pack4(&A[gid * 32 + 16 + 4 * t4]);
  a[3] = pack4(&A[(gid + 8) * 32 + 16 + 4 * t4]);
  signed char btmp[4];
  std::uint32_t b0, b1;
  for (int i = 0; i < 4; ++i) btmp[i] = B[(4 * t4 + i) * 8 + gid];
  memcpy(&b0, btmp, 4);
  for (int i = 0; i < 4; ++i) btmp[i] = B[(16 + 4 * t4 + i) * 8 + gid];
  memcpy(&b1, btmp, 4);
  int d[4] = {0, 0, 0, 0};
  mma_s8_m16n8k32(d, a, b0, b1);
  C[gid * 8 + 2 * t4] = d[0];
  C[gid * 8 + 2 * t4 + 1] = d[1];
  C[(gid + 8) * 8 + 2 * t4] = d[2];
  C[(gid + 8) * 8 + 2 * t4 + 1] = d[3];
}

// A[16][16] bf16 row-major, B[16][8] bf16 row-major
__global__ void kern_bf16(const __nv_bfloat16* A, const __nv_bfloat16* B, float* C) {
  const int lane = threadIdx.x & 31;
  const int gid = lane >> 2, t4 = lane & 3;
  std::uint32_t a[4];
  auto pack2 = [](const __nv_bfloat16* p) {
    std::uint32_t v;
    memcpy(&v, p, 4);
    return v;
  };
  a[0] = pack2(&A[gid * 16 + 2 * t4]);
  a[1] = pack2(&A[(gid + 8) * 16 + 2 * t4]);
  a[2] = pack2(&A[gid * 16 + 8 + 2 * t4]);
  a[3] = pack2(&A[(gid + 8) * 16 + 8 + 2 * t4]);
  __nv_bfloat16 btmp[2];
  btmp[0] = B[(2 * t4) * 8 + gid];
  btmp[1] = B[(2 * t4 + 1) * 8 + gid];
  std::uint32_t b0;
  memcpy(&b0, btmp, 4);
  btmp[0] = B[(8 + 2 * t4) * 8 + gid];
  btmp[1] = B[(8 + 2 * t4 + 1) * 8 + gid];
  std::uint32_t b1;
  memcpy(&b1, btmp, 4);
  float d[4] = {0, 0, 0, 0};
  mma_bf16_k16(d, a, b0, b1);
  C[gid * 8 + 2 * t4] = d[0];
  C[gid * 8 + 2 * t4 + 1] = d[1];
  C[(gid + 8) * 8 + 2 * t4] = d[2];
  C[(gid + 8) * 8 + 2 * t4 + 1] = d[3];
}

int main() {
  srand(7);
  int bad_s8 = 0, bad_bf16 = 0;

  signed char hA[16 * 32], hB[32 * 8];
  int hC[16 * 8], refC[16 * 8];
  for (int i = 0; i < 16 * 32; ++i) hA[i] = (signed char)(rand() % 9 - 4);
  for (int i = 0; i < 32 * 8; ++i) hB[i] = (signed char)(rand() % 9 - 4);
  for (int m = 0; m < 16; ++m)
    for (int n = 0; n < 8; ++n) {
      int s = 0;
      for (int k = 0; k < 32; ++k) s += (int)hA[m * 32 + k] * (int)hB[k * 8 + n];
      refC[m * 8 + n] = s;
    }
  signed char *dA, *dB;
  int* dC;
  cudaMalloc(&dA, sizeof(hA)); cudaMalloc(&dB, sizeof(hB)); cudaMalloc(&dC, sizeof(hC));
  cudaMemcpy(dA, hA, sizeof(hA), cudaMemcpyHostToDevice);
  cudaMemcpy(dB, hB, sizeof(hB), cudaMemcpyHostToDevice);
  kern_s8<<<1, 32>>>(dA, dB, dC);
  cudaError_t err = cudaDeviceSynchronize();
  if (err != cudaSuccess) { printf("s8 kernel error: %s\n", cudaGetErrorString(err)); return 2; }
  cudaMemcpy(hC, dC, sizeof(hC), cudaMemcpyDeviceToHost);
  for (int i = 0; i < 16 * 8; ++i) if (hC[i] != refC[i]) ++bad_s8;
  printf("s8  m16n8k32 decomposition: %s (%d/%d mismatches)\n", bad_s8 ? "FAIL" : "PASS", bad_s8, 128);
  if (bad_s8) {
    for (int m = 0; m < 2; ++m) {
      printf("  row %d got:", m);
      for (int n = 0; n < 8; ++n) printf(" %d", hC[m * 8 + n]);
      printf("  ref:");
      for (int n = 0; n < 8; ++n) printf(" %d", refC[m * 8 + n]);
      printf("\n");
    }
  }

  __nv_bfloat16 hAb[16 * 16], hBb[16 * 8];
  float hCb[16 * 8], refCb[16 * 8];
  for (int i = 0; i < 16 * 16; ++i) hAb[i] = __float2bfloat16((float)(rand() % 17 - 8) / 8.0f);
  for (int i = 0; i < 16 * 8; ++i) hBb[i] = __float2bfloat16((float)(rand() % 17 - 8) / 8.0f);
  for (int m = 0; m < 16; ++m)
    for (int n = 0; n < 8; ++n) {
      float s = 0;
      for (int k = 0; k < 16; ++k) s += __bfloat162float(hAb[m * 16 + k]) * __bfloat162float(hBb[k * 8 + n]);
      refCb[m * 8 + n] = s;
    }
  __nv_bfloat16 *dAb, *dBb;
  float* dCb;
  cudaMalloc(&dAb, sizeof(hAb)); cudaMalloc(&dBb, sizeof(hBb)); cudaMalloc(&dCb, sizeof(hCb));
  cudaMemcpy(dAb, hAb, sizeof(hAb), cudaMemcpyHostToDevice);
  cudaMemcpy(dBb, hBb, sizeof(hBb), cudaMemcpyHostToDevice);
  kern_bf16<<<1, 32>>>(dAb, dBb, dCb);
  err = cudaDeviceSynchronize();
  if (err != cudaSuccess) { printf("bf16 kernel error: %s\n", cudaGetErrorString(err)); return 2; }
  cudaMemcpy(hCb, dCb, sizeof(hCb), cudaMemcpyDeviceToHost);
  for (int i = 0; i < 16 * 8; ++i) if (fabsf(hCb[i] - refCb[i]) > 1e-2f) ++bad_bf16;
  printf("bf16 m16n8k16 decomposition: %s (%d/%d mismatches)\n", bad_bf16 ? "FAIL" : "PASS", bad_bf16, 128);
  if (bad_bf16) {
    printf("  got:");
    for (int n = 0; n < 8; ++n) printf(" %.3f", hCb[n]);
    printf("  ref:");
    for (int n = 0; n < 8; ++n) printf(" %.3f", refCb[n]);
    printf("\n");
  }
  return (bad_s8 || bad_bf16) ? 1 : 0;
}
