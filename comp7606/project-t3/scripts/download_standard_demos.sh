#!/bin/bash
# 标准官方 demo 下载（HF 窗口期批量拉取，含 rl + motionplanning 子目录）
# 产物：~/.maniskill/demos/<task>/（与官方 ms_download_demo 布局一致）
# 用法：bash scripts/download_standard_demos.sh
set -u
cd "$(dirname "$0")/.."
TASKS="PickCube-v1 PushCube-v1 StackCube-v1 PullCube-v1 PlugCharger-v1 PegInsertionSide-v1"
DEMO_ROOT="$HOME/.maniskill/demos"

dl_one() {
  t=$1
  d="$DEMO_ROOT/$t"
  mkdir -p "$d"
  url="https://huggingface.co/datasets/haosulab/ManiSkill_Demonstrations/resolve/main/demos/${t}.zip?download=true"
  for i in 1 2 3; do
    echo "[$t] try $i"
    curl -sL --retry 5 --retry-delay 3 -o "$d/${t}.zip.tmp" "$url"
    if [ -s "$d/${t}.zip.tmp" ] && unzip -t "$d/${t}.zip.tmp" > /dev/null 2>&1; then
      mv "$d/${t}.zip.tmp" "$d/${t}.zip"
      (cd "$d" && python -m zipfile -e "${t}.zip" . && rm "${t}.zip")
      echo "[$t] DONE: $(ls "$d" | head -3)"
      return 0
    fi
    echo "[$t] invalid zip (try $i), re-downloading"
    sleep 5
  done
  rm -f "$d/${t}.zip.tmp"
  echo "[$t] FAILED"
  return 1
}

for t in $TASKS; do
  dl_one "$t" &
done
wait
echo "== all done =="
ls "$DEMO_ROOT"
