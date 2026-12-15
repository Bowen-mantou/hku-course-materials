#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
实验日志解析：扫描 logs/*.log，提取各实验的评估指标曲线 + 最优成功率。

输出：每实验一行（编号、最终 iter、success_once、success_at_end、训练时长）。
用法：python scripts/parse_results.py [logs目录]
"""
import glob
import os
import re
import sys

import numpy as np

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:  # noqa: BLE001
    pass


def parse_log(path):
    """返回 {iter: {metric: value}} 评估记录。"""
    records = {}
    with open(path, encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()
    i = 0
    while i < len(lines):
        if "Evaluated" in lines[i]:
            m = re.search(r"Evaluated (\d+) episodes", lines[i])
            if not m:
                i += 1
                continue
            n_eps = int(m.group(1))
            # 指标行跟在后面（形如 metric: value）
            i += 1
            metrics = {}
            while i < len(lines) and re.match(r"^\S+:\s+[\d.e-]+$", lines[i].strip()):
                k, v = lines[i].strip().split(":")
                try:
                    metrics[k.strip()] = float(v.strip())
                except ValueError:
                    pass
                i += 1
            if metrics:
                records[n_eps] = metrics
            continue
        i += 1
    # 评估点按 episode 累计数排序，最后一个 = 最终评估
    final_eps = max(records) if records else None
    return records, final_eps


def main():
    logdir = sys.argv[1] if len(sys.argv) > 1 else "logs"
    logs = sorted(glob.glob(os.path.join(logdir, "*.log")))
    if not logs:
        print(f"[warn] {logdir} 下无日志")
        return
    print(f"{'exp':<38} {'eps':>5} {'succ_once':>10} {'succ_end':>9} {'best_once':>10} {'best_end':>9}")
    print("-" * 90)
    for path in logs:
        name = os.path.splitext(os.path.basename(path))[0]
        try:
            records, final_eps = parse_log(path)
        except Exception as e:  # noqa: BLE001
            print(f"{name:<38} 解析失败: {e}")
            continue
        if not records:
            print(f"{name:<38} 无评估记录")
            continue
        final = records[final_eps]
        best_once = max((m.get("success_once", 0) for m in records.values()), default=0)
        best_end = max((m.get("success_at_end", 0) for m in records.values()), default=0)
        print(
            f"{name:<38} {final_eps:>5} "
            f"{final.get('success_once', 0):>10.3f} {final.get('success_at_end', 0):>9.3f} "
            f"{best_once:>10.3f} {best_end:>9.3f}"
        )


if __name__ == "__main__":
    main()
