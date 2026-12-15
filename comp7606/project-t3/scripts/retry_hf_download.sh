#!/bin/bash
# 后台循环重试 HF 官方 demo 下载（梯子间歇性可用，github 即如此）
# 用法：bash scripts/retry_hf_download.sh PickCube-v1 [尝试次数] [间隔秒]
# 成功产物：~/.maniskill/demos/PickCube-v1/ 目录（含 trajectory 与视频）
# 说明：与官方 ms_download_demo 布局一致——成功后可直接用官方工具/脚本处理
set -u
ENV_ID=${1:-PickCube-v1}
MAX_TRIES=${2:-60}
INTERVAL=${3:-300}
DEMO_ROOT="$HOME/.maniskill/demos/$ENV_ID"

for host in "https://huggingface.co" "https://hf-mirror.com"; do
  URL="$host/datasets/haosulab/ManiSkill_Demonstrations/resolve/main/demos/${ENV_ID}.zip?download=true"
  for i in $(seq 1 "$MAX_TRIES"); do
    code=$(curl -s -o /dev/null -w "%{http_code}" --max-time 20 "$URL" 2>/dev/null)
    if [ "$code" = "200" ] || [ "$code" = "302" ]; then
      echo "[$(date +%T)] $host reachable (code $code), downloading $ENV_ID.zip ..."
      mkdir -p "$DEMO_ROOT"
      curl -sL --retry 3 -o "$DEMO_ROOT/${ENV_ID}.zip" "$URL"
      cd "$DEMO_ROOT" && python -m zipfile -e "${ENV_ID}.zip" . && rm "${ENV_ID}.zip"
      echo "[$(date +%T)] DONE: $DEMO_ROOT"
      exit 0
    fi
    echo "[$(date +%T)] try $i/$MAX_TRIES $host -> $code"
    sleep "$INTERVAL"
  done
done
echo "all retries exhausted"
exit 1
