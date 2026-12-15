# -*- coding: utf-8 -*-
"""
本地脚本专家轨迹生成器（Route A 主线）

录制循环照官方 run.py；专家逻辑 = solutions_local（移植官方 MP 逻辑 + NumJacIK）。
产物：demos/<env_id>/motionplanning/<traj_name>.h5（压缩格式，需 replay 出 state 观测）。

用法：
  python -m scripts.expert_policies.generate_demos -e PickCube-v1 -n 50 --only-count-success --record-dir data/local_demos
"""
import argparse
import os.path as osp
import time

import gymnasium as gym
import numpy as np
from tqdm import tqdm

import mani_skill.envs
from mani_skill.utils.wrappers.record import RecordEpisode

from .solutions_local import (
    solve_pick_cube,
    solve_push_cube,
    solve_pull_cube,
    solve_stack_cube,
    solve_peg_insertion_side,
    solve_plug_charger,
)

SOLUTIONS = {
    "PickCube-v1": solve_pick_cube,
    "PushCube-v1": solve_push_cube,
    "PullCube-v1": solve_pull_cube,
    "StackCube-v1": solve_stack_cube,
    "PegInsertionSide-v1": solve_peg_insertion_side,
    "PlugCharger-v1": solve_plug_charger,
}


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("-e", "--env-id", type=str, default="PickCube-v1")
    p.add_argument("-n", "--num-traj", type=int, default=10)
    p.add_argument("--only-count-success", action="store_true")
    p.add_argument("--start-seed", type=int, default=0)
    p.add_argument("--save-video", action="store_true")
    p.add_argument("--record-dir", type=str, default="data/local_demos")
    p.add_argument("--traj-name", type=str, default=None)
    return p.parse_args()


def _main(args) -> str:
    env_id = args.env_id
    env = gym.make(
        env_id,
        obs_mode="none",
        control_mode="pd_joint_pos",
        render_mode="rgb_array",
        sensor_configs=dict(shader_pack="default"),
        human_render_camera_configs=dict(shader_pack="default"),
        viewer_camera_configs=dict(shader_pack="default"),
        sim_backend="physx_cpu",
    )
    if env_id not in SOLUTIONS:
        raise RuntimeError(f"无本地脚本专家解：{env_id}，可用：{list(SOLUTIONS.keys())}")

    traj_name = args.traj_name or time.strftime("%Y%m%d_%H%M%S")
    env = RecordEpisode(
        env,
        output_dir=osp.join(args.record_dir, env_id, "motionplanning"),
        trajectory_name=traj_name,
        save_video=args.save_video,
        source_type="motionplanning",
        source_desc="local scripted expert (ported official MP logic, NumJac IK, no pinocchio/mplib)",
        video_fps=30,
        record_reward=False,
        save_on_reset=False,
    )
    output_h5_path = env._h5_file.filename
    solve = SOLUTIONS[env_id]

    pbar = tqdm(range(args.num_traj), desc=env_id)
    seed = args.start_seed
    successes, lens = [], []
    passed = 0
    while True:
        try:
            res = solve(env, seed=seed)
        except Exception as e:  # noqa: BLE001
            print(f"[seed {seed}] 解执行异常: {e}")
            res = -1
        if res == -1:
            success = False
        else:
            s = res[-1]["success"]
            success = bool(s.item()) if hasattr(s, "item") else bool(s)
            elapsed = res[-1].get("elapsed_steps")
            if elapsed is not None:
                lens.append(int(elapsed.item() if hasattr(elapsed, "item") else elapsed))
        successes.append(success)
        if args.only_count_success and not success:
            seed += 1
            env.flush_trajectory(save=False)
            if args.save_video:
                env.flush_video(save=False)
            continue
        env.flush_trajectory()
        if args.save_video:
            env.flush_video()
        pbar.update(1)
        pbar.set_postfix(
            success_rate=np.mean(successes),
            avg_len=(np.mean(lens) if lens else float("nan")),
        )
        seed += 1
        passed += 1
        if passed == args.num_traj:
            break
    pbar.close()
    env.close()
    return output_h5_path


if __name__ == "__main__":
    _main(parse_args())
