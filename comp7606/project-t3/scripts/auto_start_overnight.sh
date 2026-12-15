#!/bin/bash
# 睡眠检测启动器：内存持续空闲（≥6GB，即用户程序已关）或凌晨 1 点兜底 → 启动完整实验链
# 零值守：后台挂着，条件满足自动开跑 exp01 → exp02 → 连夜 11 实验 → 汇总
# 启动：bash scripts/auto_start_overnight.sh
set -u
cd "$(dirname "$0")/.."
DEMO_ROOT="$HOME/.maniskill/demos"

THRESHOLD_MB=6144
FALLBACK_HOUR=1

echo "[$(date +%T)] 睡眠启动器待命（空闲 ≥${THRESHOLD_MB}MB 或 $(printf '%02d:00' $FALLBACK_HOUR) 启动）"
while true; do
  FREE_MB=$(powershell -NoProfile -Command "(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1KB" 2>/dev/null | tr -d '\r ')
  HOUR=$(date +%H | sed 's/^0//')
  if [ -n "$FREE_MB" ] && { [ "$FREE_MB" -ge "$THRESHOLD_MB" ] || [ "$HOUR" -ge "$FALLBACK_HOUR" ]; }; then
    echo "[$(date +%T)] 条件满足（空闲 ${FREE_MB}MB，$HOUR 时）→ 启动实验链"
    break
  fi
  sleep 120
done
sleep 10

# ---- 完整链：exp01 → exp02 → 连夜 11 实验 ----
cd maniskill-dp
../venv/Scripts/python.exe -u train.py --env-id PickCube-v1 \
  --demo-path "$DEMO_ROOT/PickCube-v1/motionplanning/trajectory.state.pd_joint_delta_pos.physx_cpu.h5" \
  --control-mode pd_joint_delta_pos --sim-backend physx_cpu \
  --num-demos 100 --max_episode_steps 150 --total_iters 30000 \
  --exp-name exp01-pickcube-officialMP-100demos --no_capture_video --batch_size 1024 --num_eval_envs 2 \
  > /tmp/exp01.log 2>&1 || true
../venv/Scripts/python.exe -u train.py --env-id PickCube-v1 \
  --demo-path "../data/local_demos/PickCube-v1/motionplanning/20260922_180941.state.pd_joint_delta_pos.physx_cpu.h5" \
  --control-mode pd_joint_delta_pos --sim-backend physx_cpu \
  --num-demos 50 --max_episode_steps 150 --total_iters 30000 \
  --exp-name exp02-pickcube-local-50demos --no_capture_video --batch_size 1024 --num_eval_envs 2 \
  > /tmp/exp02.log 2>&1 || true
cp /tmp/exp01.log /tmp/exp02.log logs/ 2>/dev/null || true
cd ..
bash scripts/run_overnight.sh >> logs/overnight_run.log 2>&1
echo "[$(date +%T)] 全部完成"
