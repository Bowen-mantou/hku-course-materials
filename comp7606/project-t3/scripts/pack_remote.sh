#!/bin/bash
# 打包迁移到 4080 机器：代码 + 训练数据（官方 replay 产物 + 本地专家数据）
# 产物：../t3-remote-package.zip（~400MB）
# 迁移后在新机器：解压 → bash scripts/setup_env_generic.sh → bash scripts/finish_all_remote.sh
set -e
cd "$(dirname "$0")/.."
ROOT="$(pwd)"
PKG="$ROOT/../t3-remote"
rm -rf "$PKG" "$PKG.zip"
mkdir -p "$PKG/data/official_mp_state" "$PKG/data/local_demos"

echo "== 代码 =="
cp -r maniskill-dp scripts docs "$PKG/"
cp experiments.md experiment-plan.md README.md "$PKG/"

echo "== 本地专家数据 =="
cp -r data/local_demos/* "$PKG/data/local_demos/" 2>/dev/null || true

echo "== 官方 MP replay 产物 =="
for t in PickCube-v1 PushCube-v1 StackCube-v1 PullCube-v1 PlugCharger-v1 PegInsertionSide-v1; do
  src="$HOME/.maniskill/demos/$t/motionplanning/trajectory.state.pd_joint_delta_pos.physx_cpu"
  if [ -f "$src.h5" ]; then
    mkdir -p "$PKG/data/official_mp_state/$t"
    cp "$src.h5" "$src.json" "$PKG/data/official_mp_state/$t/" 2>/dev/null || true
    echo "  + $t"
  fi
done

echo "== 压缩 =="
cd "$PKG/.."
python -m zipfile -c t3-remote-package.zip t3-remote > /dev/null
ls -lh t3-remote-package.zip
echo "== 完成：$PKG.zip =="
