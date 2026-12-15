# -*- coding: utf-8 -*-
"""
ScriptedSolver —— 脚本专家运动原语（替换官方 motionplanner 的 move_to_pose/夹爪控制）

约定（与官方 run.py 一致）：
- 环境 control_mode="pd_joint_pos"，动作 8 维 = [7 臂关节角, 夹爪宽度]
- 步进走包装后的 env（RecordEpisode 才能录到），读状态走 unwrapped
"""
import numpy as np
import sapien

from .numjac_ik import NumJacIK


class ScriptedSolver:
    # 夹爪动作约定：归一化 [-1, 1]（与官方 motionplanner 一致）
    # -1 = 闭合，1 = 张开；不能用原始关节值 0.04（那是 qpos 不是动作）
    OPEN = 1.0
    CLOSED = -1.0

    def __init__(self, env, ik: NumJacIK = None, arm_speed: float = 0.25):
        """arm_speed: 关节角最大步进（rad/控制步），0.25 ≈ 官方 mplib 解的速度量级"""
        self.env = env                    # 包装后的 env（用于 step，被 RecordEpisode 记录）
        self.base = env.unwrapped         # 原始 env（用于读状态）
        self.ik = ik or NumJacIK(env)
        self.arm_speed = arm_speed
        self.elapsed_steps = 0
        self.gripper_state = self.OPEN

    # ------------------------------------------------------------------ #
    def _qpos_arm(self) -> np.ndarray:
        return self.ik.robot.get_qpos()[:, : 7].cpu().numpy()[0]

    def step_action(self, action: np.ndarray):
        obs, reward, terminated, truncated, info = self.env.step(action)
        self.elapsed_steps += 1
        self.last_result = (obs, reward, terminated, truncated, info)
        return self.last_result

    # ------------------------------------------------------------------ #
    @staticmethod
    def _slerp(q0: np.ndarray, q1: np.ndarray, t: float) -> np.ndarray:
        """四元数球面插值。"""
        q0, q1 = np.asarray(q0, float), np.asarray(q1, float)
        dot = np.clip(q0 @ q1, -1.0, 1.0)
        if dot < 0:
            q1 = -q1
            dot = -dot
        if dot > 0.9995:
            q = q0 + t * (q1 - q0)
            return q / np.linalg.norm(q)
        theta = np.arccos(dot)
        s0 = np.sin((1 - t) * theta) / np.sin(theta)
        s1 = np.sin(t * theta) / np.sin(theta)
        return s0 * q0 + s1 * q1

    def _current_tcp(self) -> sapien.Pose:
        """读当前 tcp 位姿（不改变仿真状态）。"""
        p = np.asarray(self.ik.tcp.pose.p).reshape(3)
        q = np.asarray(self.ik.tcp.pose.q).reshape(4)
        return sapien.Pose(p, q)

    def move_to_pose(self, pose: sapien.Pose, step_cm: float = 2.0, steps_per_wp: int = 3, settle_steps: int = 6, n_tries: int = 3) -> bool:
        """末端直线插值 + 逐航点 IK 执行（screw 运动的无碰撞简化版）。

        关键：逐航点 IK 保证末端轨迹近似直线；每航点多步 + 末尾驻留，
        让 PD 控制充分跟踪（否则重力下垂导致朝向滞后、手指压到物体）。
        """
        target = sapien.Pose(np.asarray(pose.p).reshape(3), np.asarray(pose.q).reshape(4))
        cur = self._current_tcp()
        dist = float(np.linalg.norm(target.p - cur.p))
        if dist < 1e-3:
            return True
        n_wp = max(10, int(np.ceil(dist / (step_cm / 100.0))))
        q_prev = self._qpos_arm()
        for i in range(1, n_wp + 1):
            t = i / n_wp
            wp = sapien.Pose(cur.p + t * (target.p - cur.p), self._slerp(cur.q, target.q, t))
            for attempt in range(n_tries):
                q_init = q_prev + (np.random.default_rng(attempt).uniform(-0.2, 0.2, 7) if attempt > 0 else 0)
                q_sol = self.ik.solve(wp, q_init=q_init)
                if q_sol is not None:
                    break
            if q_sol is None:
                return False
            q_prev = q_sol
            for _ in range(steps_per_wp):
                self.step_action(np.concatenate([q_sol, [self.gripper_state]]))
        # 末尾驻留：让臂在目标构型充分收敛（对后续精段/抓取至关重要）
        q_final = self.ik.solve(target, q_init=q_prev)
        if q_final is not None:
            for _ in range(settle_steps):
                self.step_action(np.concatenate([q_final, [self.gripper_state]]))
        return True

    def move_joint_to(self, q_target: np.ndarray, steps_per_hold: int = 3, max_dq_step: float = 0.3) -> bool:
        """关节空间插值执行（用于短距离精段：起点与终点构型相近时跟踪最紧）。

        EE 线性长距离移动的 PD 跟踪滞后明显，而关节插值在短距离上路径弯曲小、
        控制器跟踪好——与 EE 线性互补。
        """
        q_target = np.asarray(q_target, dtype=np.float64)
        q_cur = self._qpos_arm()
        dq = q_target - q_cur
        n_steps = max(4, int(np.ceil(np.max(np.abs(dq)) / max_dq_step)))
        for i in range(1, n_steps + 1):
            q = q_cur + dq * (i / n_steps)
            for _ in range(steps_per_hold):
                self.step_action(np.concatenate([q, [self.gripper_state]]))
        return True

    def open_gripper(self, t: int = 6):
        self.gripper_state = self.OPEN
        for _ in range(t):
            self.step_action(np.concatenate([self._qpos_arm(), [self.gripper_state]]))

    def close_gripper(self, t: int = 6):
        self.gripper_state = self.CLOSED
        for _ in range(t):
            self.step_action(np.concatenate([self._qpos_arm(), [self.gripper_state]]))

    def hold(self, t: int = 4):
        """原地保持（让物理稳定）。"""
        for _ in range(t):
            self.step_action(np.concatenate([self._qpos_arm(), [self.gripper_state]]))
