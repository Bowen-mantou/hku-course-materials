# COMP7606 T3 · ManiSkill × Diffusion Policy 实验方案

> 创建：2026-09-22 ｜ 状态：执行中 ｜ 预算红线：¥0（全本机，不租卡）
> 机器：Windows 11 + RTX 4060 Laptop 8G（驱动 566.26，CUDA 12 可用）+ conda
> 入口：本文件（方案/口径） + `docs/2026-09-22-work-log.md`（每日进度/坑）

## 一、任务定义（作业原文要点）

1. 基于 ManiSkill 仿真构造 **6 个机器人操作任务**，在仿真里得到专家轨迹数据集（观测-动作）
2. 用轨迹数据训练 **Diffusion Policy** 策略模型（原作业指向 real-stanford/diffusion_policy 的 train.py）
3. 在仿真环境评估**任务成功率**；选做消融：数据量 / 数据质量 / 训练超参 / 网络结构

## 二、已定决策（2026-09-22 拍板）

| 决策点 | 结论 | 理由 |
|---|---|---|
| 训练代码 | **ManiSkill 官方 DP 基线**（`examples/baselines/diffusion_policy`，README 注明 adapted from real-stanford/diffusion_policy） | 原生支持 ManiSkill demo 数据格式 + 官方公平评估脚本；Windows 可跑；原版 train.py 只吃 robomimic/zarr，需自写适配器 + 装 2022 年老版 robomimic fork（numpy<2），风险高收益低 |
| 原版仓库 | 已克隆到 `diffusion_policy/` 仅作**参考对照**，不修改运行 | 保留作业原文指向的代码出处，报告中说明改编关系 |
| 专家轨迹来源 | **主线：本地 MP 生成**（`mani_skill.examples.motionplanning.panda.run`，作业要求本地生成，2026-09-22 用户确认）；**官方 demo 作质量参照**：HF 被墙，已找到 ModelScope 社区镜像（CeeFlender/Maniskill，官方 panda_wristcam MP demo h5+视频，8 任务含全部 6 任务）下到 `data/official_reference/`，另设后台 HF 重试脚本，网络恢复即补标准版 | 本地生成 = 作业步骤 1 的字面要求；官方数据用于「判断本地生成质量好坏」的参照系 |
| 观测模态 | **state 主线**（6 任务全跑）+ **RGB 附加**（1-2 个任务，暂定 PickCube + 一个较难的） | state 训练快、8G 显存无压力、Windows 免渲染配置；RGB 贴合 DP 论文 visuomotor 叙事 |
| 6 任务选组 | **定稿（2026-09-22）：PickCube-v1、StackCube-v1、PushCube-v1、PegInsertionSide-v1、PullCube-v1、PlugCharger-v1** | 覆盖 pick/stack/push/peg/pull/plug 六类技能、由易到难；**每个任务同时满足：本地 MP solution ✅ + 官方参照数据 ✅（ModelScope 镜像覆盖）**。曾考虑 StackPyramid/DrawTriangle 替补，因镜像无其数据而弃用 |
| 消融范围 | **标准版**（1-2 周档）：① 数据量消融（如 20/50/100/200 demos）；② 数据质量消融（本地 MP vs 官方 MP 参照——同算法不同实现环境，验证本地生成质量；RL demo 若网络恢复再补） | 超参/结构消融留到结果出来后再评估是否有余力 |
| 运行环境 | **本机 Windows 原生**，conda env `maniskill`（Python 3.10）；ManiSkill CPU 仿真（Windows 不支持 GPU 并行仿真，但 CPU 仿真+训练 8G 卡完全够）；RGB 需要时再配 Vulkan | WSL 渲染受限更差，云卡违背 ¥0 预算 |
| 版本 | ManiSkill3 最新版（PyPI `mani_skill`）+ torch（Windows PyPI 版自带 CUDA） | numpy 约束 `<2.0` 由 mani_skill 依赖自动解决 |

## 三、管线

```
① 数据准备               ② 训练                    ③ 评估                    ④ 消融
ms_download_demo        train.py               evaluate.py             数据量: 20/50/100/200
  (6 任务, HF)      ──▶  (官方 DP 基线)   ──▶  (官方公平评估)    ──▶   数据质量: RL vs MP
ms_trajectory.replay      超参: pd_joint_pos        输出: 成功率            RGB 附加: 1-2 任务
  (压缩→state obs)         每任务 1 组基线
MP 本地生成（消融用）
```

- 控制模式统一 `pd_joint_pos`（官方 demo 默认控制器）；评估与训练同模式同 obs
- 每任务 max_episode_steps 按官方 `baselines.sh` 推荐（约 2×demo 平均步长）

## 四、口径纪律

1. 所有成功率必须出自**同一评估脚本、同一采样配置**（每任务 ≥100 episodes，多 seed 取均值±std）；报告里数字附「评估配置+测量方法」
2. 数据来源必须写明：下载的官方 demo 标注「官方 RL 专家，HF mani-skill/ManiSkill_Demonstrations」；MP 生成的标注「本地 mplib 运动规划，随机初始化 × N 条」——**不得模糊表述为『我们生成的专家数据』**
3. 训练代码表述为「ManiSkill 官方 DP 基线（改编自 real-stanford/diffusion_policy）」——不声称用了原版 train.py 原样跑通
4. MP 专家≠真专家：MP 解在报告中定位为「数据质量消融的弱专家对照组」，不得与 RL demo 混同对比宣称「MP 更好/更差」之外的不实结论
5. 不确定的数字标 ⚠️ 待核实；失败的实验照写进日志（含完整报错与原因），不删记录

## 五、时间线（1-2 周档）

| 里程碑 | 内容 | 目标日期 |
|---|---|---|
| M0 环境 | conda env + mani_skill + torch + demo 下载 + replay 到 state obs | 9-22 |
| M1 首个绿径 | PickCube state 基线训练 + 评估出成功率 | 9-23/24 |
| M2 全任务 | 6 任务 state 基线全部出成功率表 | 9-25/26 |
| M3 数据量消融 | PickCube（+1 难任务）20/50/100/200 | 9-27/28 |
| M4 数据质量消融 | 本地 MP 生成 → 同量数据训练对照 | 9-29/30 |
| M5 RGB 附加 | Vulkan 配置 + PickCube（+1）RGB 训练评估 | 10-01/02 |
| M6 报告 | 成功率表 + 消融结论 + 模块贡献分析 | 10-03 前 |

## 六、目录结构

```
t3/
  experiment-plan.md          ← 本文件
  docs/2026-09-22-work-log.md ← 每日日志（命令/坑/结果）
  maniskill-dp/               ← 官方 DP 基线代码（训练+评估入口）
  diffusion_policy/           ← 原版仓库（参考对照，不运行）
  scripts/                    ← 数据准备/消融/汇总脚本（自制）
  data/                       ← 项目内数据产物（replay 后的 h5）
```

## 七、待核实清单（执行中逐步确认，标 ⚠️）

- [ ] 6 任务官方 demo 是否全部可下载（`download_demo` 无参会列出全集）
- [ ] replay 压缩 demo → state obs 的确切命令与耗时
- [ ] 官方 DP 基线在 Windows 的兼容性（torch dataloader num_workers 等）
- [ ] 4060 8G 训练 batch size 上限（必要时减半）
- [ ] RGB 的 Vulkan 配置需求
