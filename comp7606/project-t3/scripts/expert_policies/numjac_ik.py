# -*- coding: utf-8 -*-
"""
数值雅可比 IK —— 自制脚本专家的运动学求解器

动机：Windows 上无 pinocchio/mplib（PyPI 无 wheel），SAPIEN 的 IK 被禁用。
方案：不依赖任何外部运动学库，直接在仿真里用有限差分构造雅可比，
      阻尼最小二乘迭代求解全 SE(3) 位姿 IK。零标定、零外部依赖。

用法：
    ik = NumJacIK(env)               # env 为单环境（非向量化）
    q = ik.solve(target_pose)        # -> np.ndarray (7,) 或 None（未收敛）
"""
import numpy as np
import sapien


def _rot_to_axis_angle(R: np.ndarray) -> np.ndarray:
    """旋转矩阵 -> 轴角向量（范数 = 角度，弧度）。"""
    # 用 log map：θ = arccos((tr(R)-1)/2)
    theta = np.arccos(np.clip((np.trace(R) - 1.0) / 2.0, -1.0, 1.0))
    if theta < 1e-8:
        return np.zeros(3)
    if np.abs(theta - np.pi) < 1e-4:
        # 绕 180°：由对称部分求轴
        A = (R + R.T) / 2.0
        # 找对角线最大项对应的轴
        i = np.argmax(np.diag(A))
        w = np.zeros(3)
        w[i] = 1.0
        # 归一化到 R 的零空间
        w = w - np.array([R[0, i], R[1, i], R[2, i]])
        w = w / (np.linalg.norm(w) + 1e-12)
        return w * theta
    w_hat = (R - R.T) / (2.0 * np.sin(theta))
    return np.array([w_hat[2, 1], w_hat[0, 2], w_hat[1, 0]]) * theta


class NumJacIK:
    """基于仿真的数值雅可比 IK（Panda 7 轴 + 固定夹爪）。"""

    def __init__(self, env, tcp_link_name: str = "panda_hand_tcp", n_arm_joints: int = 7, eps: float = 5e-3):
        base = env.unwrapped
        self.robot = base.agent.robot
        self.base = base
        self.n = n_arm_joints
        self.eps = eps
        links = self.robot.get_links()
        names = [l.name for l in links]
        if tcp_link_name not in names:
            raise ValueError(f"tcp link {tcp_link_name} not found in {names}")
        self.tcp = links[names.index(tcp_link_name)]

    # ------------------------------------------------------------------ #
    @staticmethod
    def _to_np(pose) -> sapien.Pose:
        """任意 Pose（含 tensor 底座/带 batch 维的 PoseStruct）→ numpy sapien.Pose。"""
        p = np.asarray(pose.p).reshape(3)
        q = np.asarray(pose.q).reshape(4)
        return sapien.Pose(p, q)

    def _gripper(self) -> np.ndarray:
        return self.robot.get_qpos()[:, self.n:].cpu().numpy()[0]

    def _set_arm(self, q: np.ndarray):
        qpos = np.concatenate([np.asarray(q, dtype=np.float64), self._gripper()])
        self.robot.set_qpos(qpos)
        if hasattr(self.robot, "compute_forward_kinematics"):
            self.robot.compute_forward_kinematics()

    def tcp_pose(self, q: np.ndarray) -> sapien.Pose:
        """把臂关节设为 q（瞬移，不步进物理），读 tcp 位姿（numpy 化）。"""
        self._set_arm(q)
        return self._to_np(self.tcp.pose)

    def _pose_error(self, cur: sapien.Pose, target: sapien.Pose) -> np.ndarray:
        dp = target.p - cur.p
        dR = cur.to_transformation_matrix()[:3, :3].T @ target.to_transformation_matrix()[:3, :3]
        dr = _rot_to_axis_angle(dR)
        return np.concatenate([dp, dr])

    def _jacobian(self, q: np.ndarray) -> np.ndarray:
        """6×7 几何雅可比（位置 + 姿态），中心差分。"""
        J = np.zeros((6, self.n))
        q0 = np.asarray(q, dtype=np.float64)
        for i in range(self.n):
            e = np.zeros(self.n)
            e[i] = self.eps
            p_plus = self.tcp_pose(q0 + e)
            p_minus = self.tcp_pose(q0 - e)
            err_plus = self._pose_error(p_plus, self._cur_target)  # 借用 target 临时变量
            err_minus = self._pose_error(p_minus, self._cur_target)
            J[:, i] = (err_plus - err_minus) / (2.0 * self.eps)
        self.tcp_pose(q0)  # 恢复
        return J

    # ------------------------------------------------------------------ #
    def solve(
        self,
        target: sapien.Pose,
        q_init=None,
        max_iter: int = 60,
        tol_pos: float = 5e-3,
        tol_rot: float = 3e-2,  # ~1.7°
        damping: float = 0.08,
        joint_limits=None,
    ):
        """
        阻尼最小二乘 IK。返回 (7,) 关节角；不收敛返回 None。
        joint_limits: (7,2) 数组，超出限制时裁剪并重试。
        """
        # 目标位姿归一化到 numpy（agent 工具可能返回 tensor 底座的 Pose）
        target = sapien.Pose(np.asarray(target.p), np.asarray(target.q))
        # 记录求解前状态：求解过程会用 set_qpos 瞬移机械臂，结束必须还原
        # （否则调用方以为臂还在原地，插值执行变成原地踏步，物体无接触）
        qpos_backup = self.robot.get_qpos().cpu().numpy().copy()
        if q_init is None:
            q_init = self.robot.get_qpos()[:, : self.n].cpu().numpy()[0]
        q = np.asarray(q_init, dtype=np.float64).copy()
        self._cur_target = target
        lam = damping

        def _restore():
            self.robot.set_qpos(qpos_backup[0])

        for it in range(max_iter):
            cur = self.tcp_pose(q)
            err = self._pose_error(cur, target)
            if np.linalg.norm(err[:3]) < tol_pos and np.linalg.norm(err[3:]) < tol_rot:
                _restore()
                return q
            J = self._jacobian(q)
            # 阻尼最小二乘：e = target − cur，J = ∂e/∂q → Δq = −Jᵀ(JJᵀ + λ²I)⁻¹ e
            A = J @ J.T + (lam ** 2) * np.eye(6)
            dq = -J.T @ np.linalg.solve(A, err)
            q_new = q + dq
            if joint_limits is not None:
                q_new = np.clip(q_new, joint_limits[:, 0], joint_limits[:, 1])
            q = q_new
            # 自适应阻尼：误差下降则减小，否则增大
            err_new = self._pose_error(self.tcp_pose(q), target)
            if np.linalg.norm(err_new) < np.linalg.norm(err):
                lam = max(lam * 0.7, 1e-4)
            else:
                lam = min(lam * 2.0, 2.0)
        cur = self.tcp_pose(q)
        err = self._pose_error(cur, target)
        _restore()
        if np.linalg.norm(err[:3]) < 5 * tol_pos and np.linalg.norm(err[3:]) < 5 * tol_rot:
            return q
        return None
