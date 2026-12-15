from collections import defaultdict
import numpy as np
import torch
from tqdm import tqdm
from mani_skill.utils import common

def evaluate(n: int, agent, eval_envs, device, sim_backend: str, progress_bar: bool = True):
    agent.eval()
    if progress_bar:
        pbar = tqdm(total=n)
    with torch.no_grad():
        eval_metrics = defaultdict(list)
        obs, info = eval_envs.reset()
        eps_count = 0
        while eps_count < n:
            obs = common.to_tensor(obs, device)
            action_seq = agent.get_action(obs)
            if sim_backend == "physx_cpu":
                action_seq = action_seq.cpu().numpy()
            for i in range(action_seq.shape[1]):
                obs, rew, terminated, truncated, info = eval_envs.step(action_seq[:, i])
                if truncated.any():
                    break

            if truncated.any():
                assert truncated.all() == truncated.any(), "all episodes should truncate at the same time for fair evaluation with other algorithms"
                # 兼容两代 ManiSkill 信息结构（2026-09-22 本地改动）：
                # 新（mani_skill 3.x + gymnasium 1.x, CPUGymWrapper）：info["episode"] = {metric: array(n_envs)}
                # 旧（gymnasium 0.29 时代）：info["final_info"]["episode"]
                if "final_info" in info:
                    final_info = info["final_info"]
                    if isinstance(final_info, dict):
                        for k, v in final_info["episode"].items():
                            eval_metrics[k].append(v.float().cpu().numpy())
                    else:
                        for fi in final_info:
                            for k, v in fi["episode"].items():
                                eval_metrics[k].append(v)
                elif "episode" in info:
                    for k, v in info["episode"].items():
                        if hasattr(v, "__len__"):
                            eval_metrics[k].extend(list(v))
                        else:
                            eval_metrics[k].append(v)
                else:
                    raise KeyError("info has neither 'final_info' nor 'episode'")
                eps_count += eval_envs.num_envs
                if progress_bar:
                    pbar.update(eval_envs.num_envs)
    agent.train()
    if progress_bar:
        pbar.close()  # Windows 兼容：tqdm __del__ 段错误修复
    for k in eval_metrics.keys():
        eval_metrics[k] = np.stack(eval_metrics[k])
    return eval_metrics
