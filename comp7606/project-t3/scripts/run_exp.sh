#!/bin/bash
# 单实验训练入口（统一口径：同一评估配置、同一训练脚本）
# 用法：bash scripts/run_exp.sh <exp编号> <env_id> <demo路径> <num_demos> <iters> [seed]
# 例：  bash scripts/run_exp.sh exp02 PickCube-v1 "data/local_demos/PickCube-v1/motionplanning/xxx.state.pd_joint_delta_pos.physx_cpu.h5" 50 30000
set -e
cd "$(dirname "$0")/.."
ROOT="$(pwd)"
EXP=$1; ENV_ID=$2; DEMO=$3; N_DEMOS=$4; ITERS=$5; SEED=${6:-1}
# 相对路径 → 绝对路径（train.py 在 maniskill-dp 子目录里运行，相对路径会失配）
case "$DEMO" in
  /*) : ;;          # 已是绝对
  [A-Za-z]:*) : ;;  # Windows 盘符绝对路径
  *) DEMO="$ROOT/$DEMO" ;;
esac
MAX_STEPS=$(awk -F'\t' -v e="$ENV_ID" '$1==e {print $3}' scripts/tasks.tsv)
[ -z "$MAX_STEPS" ] && MAX_STEPS=150
echo "== $EXP: $ENV_ID | demos=$N_DEMOS | iters=$ITERS | max_steps=$MAX_STEPS | seed=$SEED =="
cd maniskill-dp
../venv/Scripts/python.exe -u train.py \
  --env-id "$ENV_ID" \
  --demo-path "$DEMO" \
  --control-mode pd_joint_delta_pos --sim-backend physx_cpu \
  --num-demos "$N_DEMOS" --max_episode_steps "$MAX_STEPS" \
  --total_iters "$ITERS" --seed "$SEED" \
  --exp-name "$EXP" --no_capture_video --batch_size 1024 --num_eval_envs 2 \
  2>&1 | tee "../logs/$EXP.log"
