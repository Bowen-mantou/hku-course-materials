#!/bin/bash
# 本地生成的轨迹（压缩 pd_joint_pos）→ state 观测标准数据集
# 用法：bash scripts/replay_local.sh
set -e
cd "$(dirname "$0")/.."
V="venv/Scripts/python.exe"

for t in PickCube-v1 PushCube-v1 PullCube-v1 StackCube-v1; do
  d="data/local_demos/$t/motionplanning"
  TRAJ=$(ls "$d"/*.h5 2>/dev/null | head -1)
  [ -z "$TRAJ" ] && { echo "skip $t (无产物)"; continue; }
  OUT="${TRAJ%.h5}.state.pd_joint_delta_pos.physx_cpu.h5"
  [ -f "$OUT" ] && { echo "skip $t (已 replay)"; continue; }
  echo "== replay $t ($TRAJ) =="
  "$V" -m mani_skill.trajectory.replay_trajectory \
    --traj-path "$TRAJ" \
    --use-first-env-state -c pd_joint_delta_pos -o state \
    --save-traj --num-envs 1 -b physx_cpu 2>&1 | grep -aE "Replayed|saved|Error" | tail -1
done
echo "== done =="
ls data/local_demos/*/motionplanning/*.state.*.h5 2>/dev/null
