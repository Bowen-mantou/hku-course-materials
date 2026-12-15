# DASC7606C — Deep Learning(2026 Fall)

HKU DASC7606C《Deep Learning》课程的个人复习资料、作业与课程项目(T3)。

## 内容

### `exam-review/` — 期末复习资料

- **离线复习精读站**:`site/index.html`(全部本地文件,直接双击打开,无需联网)。章节导航:首页 + 各章 HTML + 考点地图 + 速查表;每章含中文精读、图解与可运行 Python 示例。
- **速成讲义**:`DASC7606C 期末12小时速成讲义.pdf`
- **考场小抄**:`DASC7606C 期末考前答题小抄（双语）.pdf`
- **双语模拟卷**:`DASC7606C 两套双语模拟卷与答案.pdf`
- **复习提纲**:`DASC7606C 期末复习提纲与双语模拟卷.docx`
- **冲刺计划**:`DASC7606C 考前冲刺时间表与练习.pdf`
- **英文必背**:`DASC7606C 英文必背简答与计算公式.pdf`
- **说明会讲义**:`DASC7606C 期末说明会教学讲义.pdf / .tex`
- `README.md`:复习站点使用说明

> 原课程 Lecture 幻灯片 PDF 与往年原卷 PDF **未包含**在本仓库。

### `assignment1/` — 作业 1 讲解

- `教学文档-作业1讲解.pdf / .md / .tex` — 本人整理的作业 1 讲解讲义
- `scripts/` — 解题与 OCR/分析辅助脚本(`analyze_lines.py`、`analyze_structure.py`、`verify_edges.py`、`ocr.ps1`)
- `figures/` — 题目相关配图

### `project-t3/` — COMP7606 T3: ManiSkill × Diffusion Policy

- `README.md`、`experiment-plan.md`、`experiments.md` — 项目概览、实验方案、结果记录
- `docs/` — 调研报告、工作日志、实验结果总结、项目教程
- `scripts/` — 数据准备/训练/评估脚本
- `maniskill-dp/` — 训练与评估代码(基于 ManiSkill 官方 Diffusion Policy 基线,adapted from real-stanford/diffusion_policy)

> 训练数据、模型 checkpoint、虚拟环境等大文件未纳入仓库;复现请参考 `experiment-plan.md` 与 `scripts/`。

## 使用

- 复习站:`exam-review/site/index.html`(离线可用)。
- 项目复现:Windows/CUDA 环境说明见 `project-t3/README.md`。

## 免责声明

个人学习整理,非官方资料。课程讲义、作业题面与数据的版权归 HKU/讲师/原作者所有。请勿照抄作业。
