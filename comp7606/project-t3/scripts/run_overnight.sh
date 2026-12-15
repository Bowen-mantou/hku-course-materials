#!/bin/bash
# 连夜实验链（零值守）：等当前链结束后，串行跑完全部剩余实验并汇总
# 启动：bash scripts/run_overnight.sh
set -u
cd "$(dirname "$0")/.."
DEMO_ROOT="$HOME/.maniskill/demos"

echo "[$(date +%T)] 等待当前链的 python 进程结束..."
while tasklist 2>/dev/null | grep -qi "python.exe"; do sleep 60; done
sleep 15
echo "[$(date +%T)] 开始连夜实验"
# 当前链的 exp01/exp02 日志在 /tmp，归入 logs/ 统一汇总
cp /tmp/exp01.log /tmp/exp02.log logs/ 2>/dev/null || true

run() {  # run <exp> <env> <demo_path> <n_demos> <iters>
  local EXP=$1 ENV=$2 DEMO=$3 N=$4 ITERS=$5
  echo "[$(date +%T)] == $EXP: $ENV demos=$N iters=$ITERS =="
  if [ ! -f "$DEMO" ]; then echo "[$(date +%T)] 数据缺失，跳过: $DEMO"; return 0; fi
  bash scripts/run_exp.sh "$EXP" "$ENV" "$DEMO" "$N" "$ITERS" || true
}

# --- 昂贵的 100k 实验放前面（夜里跑） ---
run exp09 PegInsertionSide-v1 "$DEMO_ROOT/PegInsertionSide-v1/motionplanning/trajectory.state.pd_joint_delta_pos.physx_cpu.h5" 100 100000
run exp10 PlugCharger-v1 "$DEMO_ROOT/PlugCharger-v1/motionplanning/trajectory.state.pd_joint_delta_pos.physx_cpu.h5" 100 100000

# --- 质量消融对照对（官方 vs 本地） ---
run exp03 PushCube-v1 "$DEMO_ROOT/PushCube-v1/motionplanning/trajectory.state.pd_joint_delta_pos.physx_cpu.h5" 100 30000
run exp04 PushCube-v1 "data/local_demos/PushCube-v1/motionplanning/20260922_181314.state.pd_joint_delta_pos.physx_cpu.h5" 50 30000
run exp05 StackCube-v1 "$DEMO_ROOT/StackCube-v1/motionplanning/trajectory.state.pd_joint_delta_pos.physx_cpu.h5" 100 30000
run exp06 StackCube-v1 "data/local_demos/StackCube-v1/motionplanning/20260922_181314.state.pd_joint_delta_pos.physx_cpu.h5" 50 30000
run exp08 PullCube-v1 "data/local_demos/PullCube-v1/motionplanning/20260922_181313.state.pd_joint_delta_pos.physx_cpu.h5" 50 30000

# --- 数据量消融（PickCube 官方 MP） ---
run exp11 PickCube-v1 "$DEMO_ROOT/PickCube-v1/motionplanning/trajectory.state.pd_joint_delta_pos.physx_cpu.h5" 20 30000
run exp12 PickCube-v1 "$DEMO_ROOT/PickCube-v1/motionplanning/trajectory.state.pd_joint_delta_pos.physx_cpu.h5" 50 30000
run exp14 PickCube-v1 "$DEMO_ROOT/PickCube-v1/motionplanning/trajectory.state.pd_joint_delta_pos.physx_cpu.h5" 200 30000

echo "[$(date +%T)] 全部实验完成，汇总结果："
venv/Scripts/python.exe scripts/parse_results.py | tee logs/OVERNIGHT_SUMMARY.txt
echo "[$(date +%T)] 完成。结果在 logs/OVERNIGHT_SUMMARY.txt"
