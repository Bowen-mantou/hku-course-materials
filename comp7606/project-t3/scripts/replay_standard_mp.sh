#!/bin/bash
# 标准官方 MP demo（1000 eps/任务）→ state 观测数据集
# 用法：bash scripts/replay_standard_mp.sh
set -e
cd "$(dirname "$0")/.."
V="venv/Scripts/python.exe"
DEMO_ROOT="$HOME/.maniskill/demos"

for t in PickCube-v1 PushCube-v1 StackCube-v1 PlugCharger-v1 PegInsertionSide-v1; do
  TRAJ="$DEMO_ROOT/$t/motionplanning/trajectory.h5"
  [ -f "$TRAJ" ] || { echo "skip $t"; continue; }
  OUT="$DEMO_ROOT/$t/motionplanning/trajectory.state.pd_joint_delta_pos.physx_cpu.h5"
  if [ -f "$OUT" ]; then
    # 完整性检查：被杀进程可能留下截断文件
    # 注意：路径必须作为独立 argv 传给 python（Git Bash 会做路径转换），
    # 不能内嵌在 -c 字符串里（/c/... 不会被转换，会误判）
    if venv/Scripts/python.exe scripts/check_h5.py "$OUT" > /dev/null 2>&1; then
      echo "skip $t (已 replay 且完整)"; continue
    fi
    echo "== $t 的 state h5 损坏，删除重放 =="
    rm -f "$OUT" "${OUT%.h5}.json"
  fi
  # Windows 安全化 JSON（标准数据通常无 rt-fast/rgbd，sed 幂等无害）
  cp "$DEMO_ROOT/$t/motionplanning/trajectory.json" "$DEMO_ROOT/$t/motionplanning/trajectory.json.orig" 2>/dev/null || true
  sed -i 's/"rt-fast"/"default"/g; s/"obs_mode": "rgbd"/"obs_mode": "state"/g' "$DEMO_ROOT/$t/motionplanning/trajectory.json"
  echo "== replay $t (1000 eps, 单进程) =="
  "$V" -m mani_skill.trajectory.replay_trajectory \
    --traj-path "$TRAJ" \
    --use-first-env-state -c pd_joint_delta_pos -o state \
    --save-traj --num-envs 1 -b physx_cpu 2>&1 | grep -aE "Replayed|saved|Error" | tail -1
done
echo "== done =="
ls -la "$DEMO_ROOT"/*/motionplanning/*.state.*.h5 2>/dev/null
