# -*- coding: utf-8 -*-
"""
本地脚本专家 —— 移植官方 MP solution 的任务逻辑，IK 换为 NumJacIK

口径：本文件策略逻辑移植自 ManiSkill 官方 motionplanning solutions（Apache-2.0），
      IK 引擎为自制数值雅可比（无 pinocchio/mplib）。生成的数据在报告中标注为
     「本地脚本专家（移植官方 MP 逻辑 + 数值雅可比 IK）」。
"""
import numpy as np
import sapien
import trimesh
from transforms3d.euler import euler2quat

from mani_skill.examples.motionplanning.base_motionplanner.utils import (
    compute_grasp_info_by_obb,
    get_actor_obb,
)
from .solver import ScriptedSolver


def _np_pose(p, q) -> sapien.Pose:
    """任意 Pose/PoseStruct → numpy sapien.Pose。"""
    return sapien.Pose(np.asarray(p).reshape(3), np.asarray(q).reshape(4))


def _tcp_pose(base) -> sapien.Pose:
    """当前 tcp 位姿（numpy）。"""
    tcp = base.agent.tcp.pose
    return _np_pose(tcp.p, tcp.q)


def solve_pick_cube(env, seed=None, debug=False):
    env.reset(seed=seed)
    solver = ScriptedSolver(env)
    base = env.unwrapped

    FINGER_LENGTH = 0.025
    obb = get_actor_obb(base.cube)
    approaching = np.array([0, 0, -1])
    target_closing = base.agent.tcp.pose.to_transformation_matrix()[0, :3, 1].cpu().numpy()
    grasp_info = compute_grasp_info_by_obb(
        obb, approaching=approaching, target_closing=target_closing, depth=FINGER_LENGTH
    )
    closing, center = grasp_info["closing"], grasp_info["center"]
    grasp_pose = base.agent.build_grasp_pose(approaching, closing, base.cube.pose.sp.p)
    grasp_pose = _np_pose(grasp_pose.p, grasp_pose.q)

    # Reach（上方 5cm，EE 线性）→ Grasp（关节插值精段）→ 合爪 → 抬起 → 移到目标点
    reach_pose = grasp_pose * sapien.Pose([0, 0, -0.05])
    if not solver.move_to_pose(reach_pose):
        return -1
    q_grasp = solver.ik.solve(grasp_pose)
    if q_grasp is None:
        return -1
    solver.move_joint_to(q_grasp)
    solver.close_gripper()
    solver.hold()
    lift_pose = sapien.Pose(grasp_pose.p + np.array([0, 0, 0.05]), grasp_pose.q)
    q_lift = solver.ik.solve(lift_pose)
    if q_lift is None:
        return -1
    solver.move_joint_to(q_lift)
    goal_pose = sapien.Pose(base.goal_site.pose.sp.p, grasp_pose.q)
    if not solver.move_to_pose(goal_pose):
        return -1
    solver.hold()
    return solver.last_result


def _solve_push_like(env, seed, direction):
    """push/pull 共用逻辑：闭爪当推杆，沿 x 推/拉到目标区。direction=±1（push=-1 从后方推，pull=+1 从前拉）"""
    env.reset(seed=seed)
    solver = ScriptedSolver(env)
    base = env.unwrapped
    solver.close_gripper()
    cur = _tcp_pose(base)
    reach = sapien.Pose(
        np.asarray(base.obj.pose.sp.p).reshape(3) + np.array([0.05 * direction, 0, 0]), cur.q
    )
    if not solver.move_to_pose(reach):
        return -1
    goal = sapien.Pose(
        np.asarray(base.goal_region.pose.sp.p).reshape(3) + np.array([0.05 * direction, 0, 0]), cur.q
    )
    if not solver.move_to_pose(goal):
        return -1
    solver.hold()
    return solver.last_result


def solve_push_cube(env, seed=None, debug=False):
    return _solve_push_like(env, seed, -1)


def solve_pull_cube(env, seed=None, debug=False):
    return _solve_push_like(env, seed, +1)


def solve_stack_cube(env, seed=None, debug=False):
    env.reset(seed=seed)
    solver = ScriptedSolver(env)
    base = env.unwrapped
    FINGER_LENGTH = 0.025
    obb = get_actor_obb(base.cubeA)
    approaching = np.array([0, 0, -1])
    target_closing = base.agent.tcp.pose.to_transformation_matrix()[0, :3, 1].cpu().numpy()
    grasp_info = compute_grasp_info_by_obb(
        obb, approaching=approaching, target_closing=target_closing, depth=FINGER_LENGTH
    )
    closing, center = grasp_info["closing"], grasp_info["center"]
    grasp_pose = base.agent.build_grasp_pose(approaching, closing, center)
    grasp_pose = _np_pose(grasp_pose.p, grasp_pose.q)
    # 角度搜索：IK 可解的第一个朝向（对应官方 dry-run 规划检查）
    chosen = None
    for angle in [0.0, 0.0, np.pi / 2, -np.pi / 2]:
        cand = grasp_pose * sapien.Pose(q=euler2quat(0, 0, angle))
        if solver.ik.solve(cand) is not None:
            chosen = cand
            break
    if chosen is None:
        return -1
    grasp_pose = chosen

    reach_pose = grasp_pose * sapien.Pose([0, 0, -0.05])
    if not solver.move_to_pose(reach_pose):
        return -1
    q_grasp = solver.ik.solve(grasp_pose)
    if q_grasp is None:
        return -1
    solver.move_joint_to(q_grasp)
    solver.close_gripper()
    solver.hold()
    lift_pose = sapien.Pose([0, 0, 0.1]) * grasp_pose
    q_lift = solver.ik.solve(lift_pose)
    if q_lift is None:
        return -1
    solver.move_joint_to(q_lift)
    # 对齐 cubeB 正上方（半高×2 处）
    goal_pose = base.cubeB.pose * sapien.Pose([0, 0, float(base.cube_half_size[2]) * 2])
    offset = np.asarray(goal_pose.p).reshape(3) - np.asarray(base.cubeA.pose.sp.p).reshape(3)
    align_pose = sapien.Pose(np.asarray(lift_pose.p).reshape(3) + offset, np.asarray(lift_pose.q).reshape(4))
    if not solver.move_to_pose(align_pose):
        return -1
    solver.open_gripper()
    solver.hold()
    return solver.last_result


def solve_peg_insertion_side(env, seed=None, debug=False):
    env.reset(seed=seed)
    solver = ScriptedSolver(env)
    base = env.unwrapped
    FINGER_LENGTH = 0.025
    obb = get_actor_obb(base.peg)
    approaching = np.array([0, 0, -1])
    target_closing = base.agent.tcp.pose.to_transformation_matrix()[0, :3, 1].cpu().numpy()
    grasp_info = compute_grasp_info_by_obb(
        obb, approaching=approaching, target_closing=target_closing, depth=FINGER_LENGTH
    )
    closing, center = grasp_info["closing"], grasp_info["center"]
    grasp_pose = base.agent.build_grasp_pose(approaching, closing, center)
    grasp_pose = _np_pose(grasp_pose.p, grasp_pose.q)
    # 抓 peg 端部（留出插入端）
    offset = sapien.Pose([-max(0.05, float(base.peg_half_sizes[0, 0]) / 2 + 0.01), 0, 0])
    grasp_pose = grasp_pose * offset

    reach_pose = grasp_pose * sapien.Pose([0, 0, -0.05])
    if not solver.move_to_pose(reach_pose):
        return -1
    q_grasp = solver.ik.solve(grasp_pose)
    if q_grasp is None:
        return -1
    solver.move_joint_to(q_grasp)
    solver.close_gripper()
    solver.hold()

    # 插入位姿 = goal * peg⁻¹ * grasp（把 peg 从当前位姿搬到 goal 所需的手部位姿）
    # 直接伺服：每轮按 peg 当前实际位姿重算手部目标，小步迭代收敛
    for _ in range(6):
        hand_target = base.goal_pose * base.peg.pose.inv() * grasp_pose
        hand_target = _np_pose(hand_target.p, hand_target.q)
        if not solver.move_to_pose(hand_target, step_cm=1.5):
            return -1
    # 最后沿手系 x 推入 5cm（插入动作）
    final = hand_target * sapien.Pose([0.05, 0, 0])
    if not solver.move_to_pose(final, step_cm=1.0):
        return -1
    solver.hold()
    return solver.last_result


def solve_plug_charger(env, seed=None, debug=False):
    env.reset(seed=seed)
    solver = ScriptedSolver(env)
    base = env.unwrapped
    FINGER_LENGTH = 0.025
    # 抓取目标：充电器底座（官方用 trimesh Box 构造 OBB）
    base_size = np.asarray(base._base_size) * 2
    obb = trimesh.primitives.Box(
        extents=base_size,
        transform=np.asarray(base.charger_base_pose.sp.to_transformation_matrix()),
    )
    approaching = np.array([0, 0, -1])
    target_closing = np.asarray(base.agent.tcp.pose.sp.to_transformation_matrix())[:3, 1]
    grasp_info = compute_grasp_info_by_obb(
        obb, approaching=approaching, target_closing=target_closing, depth=FINGER_LENGTH
    )
    closing, center = grasp_info["closing"], grasp_info["center"]
    grasp_pose = base.agent.build_grasp_pose(approaching, closing, center)
    grasp_pose = _np_pose(grasp_pose.p, grasp_pose.q)
    grasp_pose = grasp_pose * sapien.Pose(q=euler2quat(0, np.deg2rad(15), 0))

    reach_pose = grasp_pose * sapien.Pose([0, 0, -0.05])
    if not solver.move_to_pose(reach_pose):
        return -1
    q_grasp = solver.ik.solve(grasp_pose)
    if q_grasp is None:
        return -1
    solver.move_joint_to(q_grasp)
    solver.close_gripper()
    solver.hold()

    # 对齐 + 插入（位姿复合：goal * charger⁻¹ * tcp）
    pre_insert = base.goal_pose.sp * sapien.Pose([-0.05, 0.0, 0.0]) * base.charger.pose.sp.inv() * base.agent.tcp.pose.sp
    if not solver.move_to_pose(pre_insert):
        return -1
    if not solver.move_to_pose(pre_insert):
        return -1
    insert_pose = base.goal_pose.sp * base.charger.pose.sp.inv() * base.agent.tcp.pose.sp
    if not solver.move_to_pose(insert_pose):
        return -1
    solver.hold()
    return solver.last_result
