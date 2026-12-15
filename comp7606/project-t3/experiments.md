# 实验登记表

> 每个实验一行：编号 / 任务 / 数据来源 / 数据量 / 超参 / 状态 / 结果
> 口径纪律：所有成功率 = 同一评估配置（100 eps、多 seed、最优 checkpoint）；结果填入后更新本表 + work-log

## 主实验矩阵

| 编号 | 任务 | 数据 | demos | iters | 状态 | 成功率 | 备注 |
|---|---|---|---|---|---|---|---|
| exp01 | PickCube | 官方 MP | 100 | 30000 | ✅ 完成 | **success_once 0.72 / at_end 0.45** | 首个绿径 |
| exp02 | PickCube | 本地专家 | 50 | 30000 | ⏳ 排队 | — | 数据质量对照对① |
| exp03 | PushCube | 官方 MP | 100 | 30000 | ⏳ | — | |
| exp04 | PushCube | 本地专家 | 50 | 30000 | ⏳ | — | |
| exp05 | StackCube | 官方 MP | 100 | 30000 | ⏳ | — | |
| exp06 | StackCube | 本地专家 | 50 | 30000 | ⏳ | — | |
| exp07 | PullCube | 官方 RL(ckpt) | — | — | ⏸ 需 rollout | — | rl 目录只有 PPO ckpt |
| exp08 | PullCube | 本地专家 | 50 | 30000 | ⏳ | — | |
| exp09 | PegInsertionSide | 官方 MP | 100 | 100000 | ⏳ | — | 本地专家 WIP |
| exp10 | PlugCharger | 官方 MP | 100 | 100000 | ⏳ | — | 本地专家 WIP |

## 数据量消融（PickCube 官方 MP）

| 编号 | demos | 状态 | 成功率 |
|---|---|---|---|
| exp11 | 20 | ⏳ | |
| exp12 | 50 | ⏳ | |
| exp13 | 100 | = exp01 | |
| exp14 | 200 | ⏳ | |

## 数据质量消融（同任务同量对照）

- PickCube: exp01(官方MP) vs exp02(本地) — 主对照
- PushCube: exp03 vs exp04；StackCube: exp05 vs exp06
- 若有 RL 数据再加：官方 RL vs 官方 MP vs 本地

## 可选超参/结构消融（时间有余再做）

- exp15: DDIM 10 步推理 vs 100 步 DDPM（不重训，改推理）
- exp16: pred_horizon 16 vs 32；act_horizon 8 vs 4
- exp17: unet_dims 减半（结构消融）

## 数据资产清单

| 数据 | 位置 | 规模 | 状态 |
|---|---|---|---|
| 官方 MP（标准） | ~/.maniskill/demos/*/motionplanning/ | 1000 eps × 5 任务 | ✅ 已下载，replay 4/5（PlugCharger 补跑中） |
| 官方参照（wristcam） | data/official_reference/ | 50 eps × 6 任务 | ✅ 已 replay |
| 官方 RL ckpt | ~/.maniskill/demos/*/rl/ | PPO ckpt × 4 任务 | ⏸ rollout 方式待调研 |
| 官方 teleop | ~/.maniskill/demos/PickCube-v1/teleop/ | 待查 | ⏳ |
| 本地专家 | data/local_demos/ | **50 + 200 eps × 4 任务**（两批，均已 replay 到 state） | ✅ 完成；200 条批次支持本地数据量消融（可选 exp15-18） |
