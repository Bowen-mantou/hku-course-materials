#!/bin/bash
# 本地运动规划生成专家轨迹（数据来源 B 路线；官方 demo 下载受阻时的主线，也是数据质量消融的数据源）
# 产物：demos/motionplanning/<env_id>/ 下的 trajectory 文件（无观测压缩格式，需 replay 后使用）
# 用法：bash scripts/gen_mp_demos.sh [num-episodes]
set -e
cd "$(dirname "$0")/.."
V="venv/Scripts/python.exe"
N=${1:-10}   # 每任务生成轨迹数（MP 生成慢，先小量试跑）

TASKS="PickCube-v1 StackCube-v1 PushCube-v1 PegInsertionSide-v1 StackPyramid-v1 DrawTriangle-v1"

for t in $TASKS; do
  echo "== generating MP demos for $t (n=$N) =="
  # ⚠️ 参数待实测核实：官方示例为 -e 指定任务；episode 数量控制参数名需 run.py -h 确认
  "$V" -m mani_skill.examples.motionplanning.panda.run -e "$t" --num-episodes "$N" || true
done
echo "== done. outputs under demos/motionplanning/ =="
