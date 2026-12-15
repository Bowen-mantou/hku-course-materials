#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""h5 完整性检查：exit 0 = 可打开（含 ≥1 条轨迹）；exit 1 = 损坏/缺失。
用法：python check_h5.py <file.h5>   （路径作为独立 argv 传递，避免内嵌引号问题）"""
import sys

import h5py


def main():
    path = sys.argv[1]
    try:
        f = h5py.File(path, "r")
        n = len([k for k in f.keys() if k.startswith("traj_")])
        f.close()
        if n == 0:
            print(f"EMPTY (0 trajs): {path}")
            sys.exit(1)
        print(f"OK ({n} trajs): {path}")
        sys.exit(0)
    except Exception as e:  # noqa: BLE001
        print(f"BAD ({type(e).__name__}): {path}")
        sys.exit(1)


if __name__ == "__main__":
    main()
