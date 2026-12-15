#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
演示数据质量分析工具 —— 本地 MP 生成 vs 官方参照的量化对比

用法：
  python inspect_demos.py <file.h5|file.json> [更多文件...]

对每个文件输出：
  - 来源（json 的 source_type / 本地生成标注）
  - episode 数、步长统计（min/mean/median/max）
  - 成功率（h5 按 success 逐步标志；json 按 episodes[].success）
  - 动作维度与幅值统计（h5）
多文件时输出并排对比表。

口径：本地生成与官方参照的数据布局一致（ManiSkill traj_* / episodes 格式），
      因此可直接并排比较；成功率口径 = episode 最终是否 success（h5 取 success[-1]）。
"""
import argparse
import json
import statistics
import sys

import h5py
import numpy as np

try:
    sys.stdout.reconfigure(encoding="utf-8")  # Windows GBK 控制台防乱码
except Exception:  # noqa: BLE001
    pass


def analyze_h5(path):
    info = {"path": path, "kind": "h5"}
    with h5py.File(path, "r") as f:
        traj_keys = [k for k in f.keys() if k.startswith("traj_")]
        n = len(traj_keys)
        if n == 0:
            # 尝试 ManiSkill 标准命名
            print(f"[warn] {path}: 未找到 traj_* 组，顶层键: {list(f.keys())[:10]}")
            return info
        lens, succ, act_mags, act_dims = [], [], [], None
        for k in sorted(traj_keys, key=lambda x: int(x.split("_")[1])):
            g = f[k]
            a = g["actions"][:]
            lens.append(a.shape[0])
            act_dims = a.shape[1]
            act_mags.append(float(np.mean(np.abs(a))))
            if "success" in g:
                s = g["success"][:]
                succ.append(bool(s[-1]) if len(s) else False)
        info.update(
            num_episodes=n,
            length_min=min(lens),
            length_mean=round(statistics.mean(lens), 1),
            length_median=statistics.median(lens),
            length_max=max(lens),
            success_rate=round(sum(succ) / n, 3) if succ else None,
            action_dim=act_dims,
            mean_abs_action=round(statistics.mean(act_mags), 4),
        )
    return info


def analyze_json(path):
    info = {"path": path, "kind": "json"}
    with open(path, encoding="utf-8") as fp:
        d = json.load(fp)
    ei = d.get("env_info", {})
    info.update(
        env_id=ei.get("env_id"),
        robot=ei.get("env_kwargs", {}).get("robot_uids"),
        obs_mode=ei.get("env_kwargs", {}).get("obs_mode"),
        control_mode=ei.get("env_kwargs", {}).get("control_mode"),
        sim_backend=ei.get("env_kwargs", {}).get("sim_backend"),
        max_episode_steps=ei.get("max_episode_steps"),
        source_type=d.get("source_type"),
        source_desc=(d.get("source_desc") or "")[:60],
    )
    eps = d.get("episodes", [])
    if eps:
        lens = [e.get("elapsed_steps", 0) for e in eps]
        info.update(
            num_episodes=len(eps),
            length_min=min(lens),
            length_mean=round(statistics.mean(lens), 1),
            length_median=statistics.median(lens),
            length_max=max(lens),
            success_rate=round(sum(1 for e in eps if e.get("success")) / len(eps), 3),
        )
    return info


FIELDS = [
    ("num_episodes", "episodes", "{:>8}"),
    ("length_mean", "len.mean", "{:>8}"),
    ("length_median", "len.med", "{:>8}"),
    ("length_min", "len.min", "{:>7}"),
    ("length_max", "len.max", "{:>7}"),
    ("success_rate", "succ", "{:>6}"),
    ("action_dim", "act.dim", "{:>7}"),
    ("mean_abs_action", "|a|mean", "{:>8}"),
    ("control_mode", "ctrl", "{:<22}"),
    ("sim_backend", "backend", "{:<10}"),
    ("source_type", "source", "{:<14}"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    args = ap.parse_args()

    rows = []
    for p in args.files:
        try:
            rows.append(analyze_h5(p) if p.endswith(".h5") else analyze_json(p))
        except Exception as e:  # noqa: BLE001
            print(f"[error] {p}: {e}")
    if not rows:
        sys.exit(1)

    print("=" * 100)
    header = "| " + " | ".join(f[1] for f in FIELDS) + " |  path"
    print(header)
    print("|" + "-" * (len(header) - 2) + "|")
    for r in rows:
        cells = []
        for key, _label, fmt in FIELDS:
            v = r.get(key)
            cells.append(fmt.format("—" if v is None else v))
        print("| " + " | ".join(cells) + f" |  {r['path']}")
    print("=" * 100)

    # 成功率口径差异提示
    if any(r.get("success_rate") is not None for r in rows):
        print("注：h5 成功率 = success[-1]（episode 末帧标志）；json 成功率 = episodes[].success")
        print("    官方参照成功率 <1 时，本地生成对标 = 达到同等或更高成功率 + 步长分布接近")


if __name__ == "__main__":
    main()
