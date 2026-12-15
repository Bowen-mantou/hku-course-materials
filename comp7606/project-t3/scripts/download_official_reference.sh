#!/bin/bash
# 官方参照数据批量下载：ModelScope 社区镜像 CeeFlender/Maniskill
# 内容：官方 MP demo（panda_wristcam 变体）h5 + JSON 元数据 + 5 个演示视频/任务
# 用途：本地 MP 生成质量的对照基准（报告口径：官方 MP demo·wristcam 变体·社区镜像）
# 用法：bash scripts/download_official_reference.sh
set -u
cd "$(dirname "$0")/.."
BASE="https://modelscope.cn/datasets/CeeFlender/Maniskill/resolve/master/demos"
TASKS="PickCube-v1 PushCube-v1 StackCube-v1 PullCube-v1 PlugCharger-v1 PegInsertionSide-v1"

for t in $TASKS; do
  d="data/official_reference/$t"
  mkdir -p "$d/videos"
  stem="${t}_mp_wrist"
  echo "== $t =="
  [ -f "$d/$stem.json" ] || curl -sL --retry 3 -o "$d/$stem.json" "$BASE/$t/motionplanning/$stem.json" &
  [ -f "$d/$stem.h5" ] || curl -sL --retry 3 -o "$d/$stem.h5" "$BASE/$t/motionplanning/$stem.h5" &
  for i in 0 5 10 15 20; do
    [ -f "$d/videos/$i.mp4" ] || curl -sL --retry 2 -o "$d/videos/$i.mp4" "$BASE/$t/motionplanning/$i.mp4" &
  done
  wait
done
echo "== all done =="
du -sh data/official_reference
