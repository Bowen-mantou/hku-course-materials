#!/bin/bash
# 通用环境安装（新机器/4080 机用）——不硬编码任何本机路径
# 步骤：找 python 3.10-3.13 → venv → 阿里直链 torch cu124 → PyPI mani_skill
# 用法：bash scripts/setup_env_generic.sh [python路径]
#   - 不带参数：自动探测（py launcher / conda / 常见路径）
#   - 带参数：指定 python 解释器
set -e
cd "$(dirname "$0")/.."
V="venv/Scripts/python.exe"

find_python() {
  # 1) py launcher 列出的 3.10-3.13
  for v in 3.13 3.12 3.11 3.10; do
    if py -$v -c "import sys" >/dev/null 2>&1; then py -$v -c "import sys; print(sys.executable)"; return; fi
  done
  # 2) 裸 python
  for p in python python3; do
    if command -v $p >/dev/null 2>&1 && $p -c "import sys; assert sys.version_info[:2] >= (3,10) and sys.version_info[:2] <= (3,13)" 2>/dev/null; then
      command -v $p; return
    fi
  done
  return 1
}

if [ ! -f "$V" ]; then
  if [ -n "${1:-}" ]; then
    PY="$1"
  else
    PY=$(find_python) || { echo "未找到 python 3.10-3.13。请安装 Python 3.11 或 3.12（python.org 下载安装器）后重跑，或显式指定：bash scripts/setup_env_generic.sh <python路径>"; exit 1; }
  fi
  echo "== 用 $PY 建 venv =="
  "$PY" -m venv venv
fi

echo "== pip 升级 =="
"$V" -m pip install -U pip -q

echo "== torch（阿里直链，约 2.5GB，断点续传） =="
if ! "$V" -c "import torch; assert torch.cuda.is_available()" 2>/dev/null; then
  TORCH_URL="https://mirrors.aliyun.com/pytorch-wheels/cu124/torch-2.6.0%2Bcu124-cp311-cp311-win_amd64.whl"
  # 按 python 版本选 wheel（默认 cp311；3.10/3.12/3.13 需换 URL）
  PYVER=$("$V" -c "import sys; print(f'{sys.version_info[0]}{sys.version_info[1]}')")
  case "$PYVER" in
    310) TORCH_URL="https://mirrors.aliyun.com/pytorch-wheels/cu124/torch-2.6.0%2Bcu124-cp310-cp310-win_amd64.whl" ;;
    312) TORCH_URL="https://mirrors.aliyun.com/pytorch-wheels/cu124/torch-2.6.0%2Bcu124-cp312-cp312-win_amd64.whl" ;;
    313) TORCH_URL="https://mirrors.aliyun.com/pytorch-wheels/cu124/torch-2.6.0%2Bcu124-cp313-cp313-win_amd64.whl" ;;
  esac
  curl -sL -C - --retry 3 -o .torch_cu124.whl "$TORCH_URL"
  "$V" -m pip install .torch_cu124.whl -q
fi

echo "== mani_skill + 依赖 =="
"$V" -m pip install mani_skill diffusers tensorboard tyro -q
"$V" -m pip install -e maniskill-dp --no-deps -q

echo "== 验证 =="
"$V" -c "import torch, mani_skill; print('torch', torch.__version__, 'cuda', torch.cuda.is_available()); print('mani_skill', mani_skill.__version__)"
echo "== 完成 =="
