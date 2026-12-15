#!/bin/bash
# 官方 demo / MP 生成轨迹 → 标准 IL 数据集（state 观测 + 指定控制器）
# 参数与官方 replay_for_il_baselines.sh 一致；产物同目录 trajectory.state.<ctrl>.physx_cpu.h5
# 用法：bash scripts/replay_all.sh <数据根目录>   （默认 ~/.maniskill/demos）
set -e
cd "$(dirname "$0")/.."
V="venv/Scripts/python.exe"
DEMO_PATH="${1:-$HOME/.maniskill/demos}"

# 读取 tasks.tsv：env_id control_mode（前两列）
while IFS=$'\t' read -r env_id ctrl _; do
  [ -z "$env_id" ] || [[ "$env_id" == \#* ]] && continue
  for src in motionplanning rl; do
    TRAJ="$DEMO_PATH/$env_id/$src/trajectory.h5"
    if [ -f "$TRAJ" ]; then
      echo "== replay $TRAJ -> state / $ctrl =="
      "$V" -m mani_skill.trajectory.replay_trajectory \
        --traj-path "$TRAJ" \
        --use-first-env-state -c "$ctrl" -o state \
        --save-traj --num-envs 10 -b physx_cpu
      break   # 有 MP 用 MP；否则用 rl
    fi
  done
done < scripts/tasks.tsv
echo "== done =="
