# sm75 实验隔离区

本目录仅用于 RTX 2060 SUPER / Turing sm_75 兼容性实验，不属于 TARE CN 主流水线。

## 已核验事实

- 官方 tela 支持 sm_86 / sm_89 / sm_120 / sm_121，不支持 sm_75。
- 直接设置 `CMAKE_CUDA_ARCHITECTURES=75` 会因 bf16、MMA、cp.async 等需要 sm_80+ 的能力而编译失败。
- 社区 fork `tlsneo/tela-v100` 分支 `feature/ac922-sm70` 仅提供基础 A16/FP32/WMMA 后端，缺少 engine/CLI。
- 该 fork 的 Ref2VA attention 数值测试失败，不能作为生产生成后端。

## 社区参考：Niko1221/Strata Turing 移植

- 仓库 `Niko1221/Strata`，commit `aad5bb1`，标题 "Turing port: run on RTX 20 (sm_75) and newer"。
- 声称已在 RTX 2070（sm_75）上完成端到端验证：模型加载、API 服务、推理输出与 sm_120 构建版一致。
- 核心改动：
  - 将最低计算能力要求从 sm_120 放宽到 7.5。
  - 针对 Turing 显卡 64KB 共享内存上限（默认仅 48KB 可用）调整计算内核分块策略，避免 "invalid argument" 崩溃。
  - CMake 默认支持 7.5 架构，移除实验性标志。
- 该路径仍属**社区实验**，非官方合并，不得作为生产依赖。
- 后续若要走通，需在该仓库 commit 基础上自行编译，验证输出与官方 sm_120 构建版一致后方可考虑纳入主流水线。

## 使用边界

- 实验失败不得修改主流水线 `src/tarecn/`。
- 不自动下载完整模型。
- 不把未签名二进制加入主 PATH。
- 所有实验日志和输出留在本目录。

## 实验步骤

1. 克隆 `tlsneo/tela-v100` 到本目录。
2. 切换 `feature/ac922-sm70`。
3. 仅扩展架构 guard 到 sm_75。
4. 运行基础测试和 attention 数值测试。
5. 将结果写入 `results/`。
