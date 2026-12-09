// Probe which mma.sync shapes ptxas accepts for sm_75 (correct operand signatures).
#include <cstdint>

// f16 m16n8k8: D=4xf32, A=2xb32, B=1xb32
__global__ void k_f16_k8(float* o, const uint32_t* a, const uint32_t* b) {
  float d[4] = {0, 0, 0, 0};
  asm volatile("mma.sync.aligned.m16n8k8.row.col.f32.f16.f16.f32 {%0,%1,%2,%3}, {%4,%5}, {%6}, {%0,%1,%2,%3};"
               : "+f"(d[0]), "+f"(d[1]), "+f"(d[2]), "+f"(d[3])
               : "r"(a[0]), "r"(a[1]), "r"(b[0]));
  o[threadIdx.x] = d[0] + d[1] + d[2] + d[3];
}

// s8 m8n8k16: D=2xs32, A=1xb32, B=1xb32
__global__ void k_s8_m8k16(int* o, const uint32_t* a, const uint32_t* b) {
  int d[2] = {0, 0};
  asm volatile("mma.sync.aligned.m8n8k16.row.col.s32.s8.s8.s32 {%0,%1}, {%2}, {%3}, {%0,%1};"
               : "+r"(d[0]), "+r"(d[1])
               : "r"(a[0]), "r"(b[0]));
  o[threadIdx.x] = d[0] + d[1];
}

// s8 m16n8k16: D=4xs32, A=2xb32, B=1xb32
__global__ void k_s8_m16k16(int* o, const uint32_t* a, const uint32_t* b) {
  int d[4] = {0, 0, 0, 0};
  asm volatile("mma.sync.aligned.m16n8k16.row.col.s32.s8.s8.s32 {%0,%1,%2,%3}, {%4,%5}, {%6}, {%0,%1,%2,%3};"
               : "+r"(d[0]), "+r"(d[1]), "+r"(d[2]), "+r"(d[3])
               : "r"(a[0]), "r"(a[1]), "r"(b[0]));
  o[threadIdx.x] = d[0] + d[1] + d[2] + d[3];
}

// s8 m16n8k32: D=4xs32, A=4xb32, B=2xb32
__global__ void k_s8_m16k32(int* o, const uint32_t* a, const uint32_t* b) {
  int d[4] = {0, 0, 0, 0};
  asm volatile("mma.sync.aligned.m16n8k32.row.col.s32.s8.s8.s32 {%0,%1,%2,%3}, {%4,%5,%6,%7}, {%8,%9}, {%0,%1,%2,%3};"
               : "+r"(d[0]), "+r"(d[1]), "+r"(d[2]), "+r"(d[3])
               : "r"(a[0]), "r"(a[1]), "r"(a[2]), "r"(a[3]), "r"(b[0]), "r"(b[1]));
  o[threadIdx.x] = d[0] + d[1] + d[2] + d[3];
}

// f16 m16n8k16 (expected unsupported)
__global__ void k_f16_k16(float* o, const uint32_t* a, const uint32_t* b) {
  float d[4] = {0, 0, 0, 0};
  asm volatile("mma.sync.aligned.m16n8k16.row.col.f32.f16.f16.f32 {%0,%1,%2,%3}, {%4,%5,%6,%7}, {%8,%9}, {%0,%1,%2,%3};"
               : "+f"(d[0]), "+f"(d[1]), "+f"(d[2]), "+f"(d[3])
               : "r"(a[0]), "r"(a[1]), "r"(a[2]), "r"(a[3]), "r"(b[0]), "r"(b[1]));
  o[threadIdx.x] = d[0] + d[1] + d[2] + d[3];
}
