#!/bin/bash
# 等待 exp10（孤儿 PlugCharger 训练）结束后，串行跑完剩余全部实验
# 启动：bash scripts/wait_and_finish.sh
set -u
cd "$(dirname "$0")/.."
DEMO_ROOT="$HOME/.maniskill/demos"

echo "[$(date +%T)] 等待 exp10 结束..."
while tasklist 2>/dev/null | grep -qi "python.exe"; do sleep 120; done
sleep 15
echo "[$(date +%T)] exp10 结束，开始剩余实验链"

run() {  # run <exp> <env> <demo_path> <n_demos> <iters>
  local EXP=$1 ENV=$2 DEMO=$3 N=$4 ITERS=$5
  echo "[$(date +%T)] == $EXP: $ENV demos=$N iters=$ITERS =="
  if [ ! -f "$DEMO" ]; then echo "[$(date +%T)] 数据缺失，跳过: $DEMO"; return 0; fi
  bash scripts/run_exp.sh "$EXP" "$ENV" "$DEMO" "$N" "$ITERS" || true
}

run exp09 PegInsertionSide-v1 "$DEMO_ROOT/PegInsertionSide-v1/motionplanning/trajectory.state.pd_joint_delta_pos.physx_cpu.h5" 100 100000
run exp02 PickCube-v1 "data/local_demos/PickCube-v1/motionplanning/20260922_180941.state.pd_joint_delta_pos.physx_cpu.h5" 50 30000
run exp03 PushCube-v1 "$DEMO_ROOT/PushCube-v1/motionplanning/trajectory.state.pd_joint_delta_pos.physx_cpu.h5" 100 30000
run exp04 PushCube-v1 "data/local_demos/PushCube-v1/motionplanning/20260922_181314.state.pd_joint_delta_pos.physx_cpu.h5" 50 30000
run exp05 StackCube-v1 "$DEMO_ROOT/StackCube-v1/motionplanning/trajectory.state.pd_joint_delta_pos.physx_cpu.h5" 100 30000
run exp06 StackCube-v1 "data/local_demos/StackCube-v1/motionplanning/20260922_181314.state.pd_joint_delta_pos.physx_cpu.h5" 50 30000
run exp08 PullCube-v1 "data/local_demos/PullCube-v1/motionplanning/20260922_181313.state.pd_joint_delta_pos.physx_cpu.h5" 50 30000
run exp11 PickCube-v1 "$DEMO_ROOT/PickCube-v1/motionplanning/trajectory.state.pd_joint_delta_pos.physx_cpu.h5" 20 30000
run exp12 PickCube-v1 "$DEMO_ROOT/PickCube-v1/motionplanning/trajectory.state.pd_joint_delta_pos.physx_cpu.h5" 50 30000
run exp14 PickCube-v1 "$DEMO_ROOT/PickCube-v1/motionplanning/trajectory.state.pd_joint_delta_pos.physx_cpu.h5" 200 30000

cp /tmp/exp01.log logs/ 2>/dev/null || true
echo "[$(date +%T)] 汇总结果："
venv/Scripts/python.exe scripts/parse_results.py | tee logs/FINAL_SUMMARY.txt
echo "[$(date +%T)] 全部完成，结果在 logs/FINAL_SUMMARY.txt"
