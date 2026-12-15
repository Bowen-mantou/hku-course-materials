#!/bin/bash
# 6 任务 state 基线训练（官方 DP 基线 train.py）
# 用法：bash scripts/train_all.sh [seed] [num_demos] [total_iters_override]
# 数据：replay 产物 trajectory.state.<ctrl>.physx_cpu.h5（先跑 scripts/replay_all.sh）
set -e
cd "$(dirname "$0")/.."
V="venv/Scripts/python.exe"
SEED=${1:-1}
NUM_DEMOS=${2:-100}
OVERRIDE_ITERS=${3:-}
DEMO_PATH="${DEMO_PATH:-$HOME/.maniskill/demos}"

while IFS=$'\t' read -r env_id ctrl max_steps iters note; do
  [ -z "$env_id" ] || [[ "$env_id" == \#* ]] && continue
  ITERS=${OVERRIDE_ITERS:-$iters}
  TRAJ="$DEMO_PATH/$env_id/motionplanning/trajectory.state.$ctrl.physx_cpu.h5"
  if [ ! -f "$TRAJ" ]; then
    TRAJ="$DEMO_PATH/$env_id/rl/trajectory.state.$ctrl.physx_cpu.h5"
  fi
  echo "== train $env_id ($ctrl, $NUM_DEMOS demos, $ITERS iters, seed $SEED) =="
  "$V" train.py --env-id "$env_id" \
    --demo-path "$TRAJ" \
    --control-mode "$ctrl" --sim-backend physx_cpu \
    --num-demos "$NUM_DEMOS" --max_episode_steps "$max_steps" \
    --total_iters "$ITERS" --seed "$SEED" \
    --exp-name "dp-${env_id}-state-${NUM_DEMOS}demos-s${SEED}"
done < scripts/tasks.tsv
echo "== done =="
