#!/bin/bash
# 官方参照数据（wristcam MP demo）→ state 观测标准 IL 数据集
# Windows 三坑解法（实测验证 2026-09-22）：
#   1. JSON shader_pack "rt-fast"→"default"（rt 渲染在 Windows SAPIEN 上段错误）
#   2. JSON obs_mode "rgbd"→"state"（腕部相机渲染创建即崩）
#   3. --num-envs 1（replay 工具的 multiprocessing spawn 在 Windows 上崩）
# 用法：bash scripts/replay_official_ref.sh [--count N]
set -e
cd "$(dirname "$0")/.."
V="venv/Scripts/python.exe"
COUNT=""
[ "$1" = "--count" ] && COUNT="--count $2"

for t in PickCube-v1 PushCube-v1 StackCube-v1 PullCube-v1 PlugCharger-v1 PegInsertionSide-v1; do
  d="data/official_reference/$t"
  stem="${t}_mp_wrist"
  [ -f "$d/$stem.h5" ] || { echo "skip $t (no h5)"; continue; }
  # 修改 JSON 副本（保留 .orig 原件）
  cp "$d/$stem.json" "$d/$stem.json.orig" 2>/dev/null || true
  sed -i 's/"rt-fast"/"default"/g; s/"obs_mode": "rgbd"/"obs_mode": "state"/g' "$d/$stem.json"
  echo "== replay $t =="
  "$V" -m mani_skill.trajectory.replay_trajectory \
    --traj-path "$d/$stem.h5" \
    --use-first-env-state -c pd_joint_delta_pos -o state \
    --save-traj --num-envs 1 -b physx_cpu $COUNT 2>&1 | grep -E "Replayed|saved|Error|error" | tail -2
done
echo "== done =="
ls data/official_reference/*/*.state.*.h5 2>/dev/null
