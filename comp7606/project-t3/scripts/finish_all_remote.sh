#!/bin/bash
# 4080 机器上的剩余实验链（相对路径由 run_exp.sh 自动绝对化）
# 前置：setup_env_generic.sh 完成；数据在 data/official_mp_state/ 与 data/local_demos/
set -u
cd "$(dirname "$0")/.."

run() {  # run <exp> <env> <demo_path> <n_demos> <iters>
  local EXP=$1 ENV=$2 DEMO=$3 N=$4 ITERS=$5
  echo "[$(date +%T)] == $EXP: $ENV demos=$N iters=$ITERS =="
  [ -f "$DEMO" ] || { echo "数据缺失，跳过: $DEMO"; return 0; }
  bash scripts/run_exp.sh "$EXP" "$ENV" "$DEMO" "$N" "$ITERS" || true
}

# --- 本地专家 4 实验（路径 bug 已修） ---
run exp02 PickCube-v1 "data/local_demos/PickCube-v1/motionplanning/20260922_180941.state.pd_joint_delta_pos.physx_cpu.h5" 50 30000
run exp04 PushCube-v1 "data/local_demos/PushCube-v1/motionplanning/20260922_181314.state.pd_joint_delta_pos.physx_cpu.h5" 50 30000
run exp06 StackCube-v1 "data/local_demos/StackCube-v1/motionplanning/20260922_181314.state.pd_joint_delta_pos.physx_cpu.h5" 50 30000
run exp08 PullCube-v1 "data/local_demos/PullCube-v1/motionplanning/20260922_181313.state.pd_joint_delta_pos.physx_cpu.h5" 50 30000

# --- 官方数据剩余 ---
run exp14 PickCube-v1 "data/official_mp_state/PickCube-v1/trajectory.state.pd_joint_delta_pos.physx_cpu.h5" 200 30000
run exp09 PegInsertionSide-v1 "data/official_mp_state/PegInsertionSide-v1/trajectory.state.pd_joint_delta_pos.physx_cpu.h5" 100 100000
run exp10 PlugCharger-v1 "data/official_mp_state/PlugCharger-v1/trajectory.state.pd_joint_delta_pos.physx_cpu.h5" 100 100000

echo "[$(date +%T)] 汇总结果："
venv/Scripts/python.exe scripts/parse_results.py | tee logs/FINAL_SUMMARY.txt
echo "[$(date +%T)] 全部完成"
