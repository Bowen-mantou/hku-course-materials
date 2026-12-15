# COMP7606 T3 · ManiSkill × Diffusion Policy

> HKU COMP7606 课程项目：ManiSkill 仿真 6 任务 → 专家轨迹 → Diffusion Policy 训练 → 成功率评估 + 消融
> 本机：Windows 11 + RTX 4060 Laptop 8G ｜ 预算 ¥0

## 文档索引（编号 = 阅读顺序）

| # | 文档 | 内容 |
|---|---|---|
| 1 | [`experiment-plan.md`](experiment-plan.md) | 方案、已定决策、口径纪律、时间线 |
| 2 | [`docs/2026-09-22-调研报告.md`](docs/2026-09-22-调研报告.md) | 平台/算法/数据/评估/消融设计/风险/参考文献 |
| 3 | [`docs/2026-09-22-work-log.md`](docs/2026-09-22-work-log.md) | 每日进度与踩坑 |

## 目录结构

```
t3/
  experiment-plan.md          方案与决策
  docs/                       调研报告 + 每日日志
  maniskill-dp/               官方 Diffusion Policy 基线（训练/评估入口，adapted from real-stanford/diffusion_policy）
  diffusion_policy/           原版仓库克隆（仅对照参考，不运行，不入 git）
  scripts/                    数据准备/训练/评估/消融脚本
  setup_env.sh                环境一键安装（venv + torch cu124 阿里直链 + mani_skill）
  venv/                       Python 3.11 虚拟环境（不入 git）
  data/  demos/  runs/        数据与训练产物（不入 git，路径见 work-log）
```

## 快速开始

```bash
# 1. 环境（网络受限，走阿里直链 torch + PyPI）
bash setup_env.sh

# 2. 数据：官方 demo（需 HuggingFace 可达）或本地 MP 生成（见 scripts/gen_mp_demos.sh）
# 3. 训练与评估：见 scripts/train_all.sh / eval_all.sh，逐任务超参见 scripts/tasks.tsv
```

## 口径纪律（速记）

- 成功率统一评估口径（同一脚本、≥100 episodes、多 seed）
- 数据来源如实标注：官方 RL demo / 官方 MP demo / 本地 MP 生成——MP 专家依赖真值位姿，不与 RL 专家混同
- 训练代码表述为「ManiSkill 官方 DP 基线（改编自 real-stanford/diffusion_policy）」
