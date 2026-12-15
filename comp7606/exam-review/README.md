# DASC7606C Deep Learning · 期末复习中文精读站

> 基于 HKU DASC7606C《Deep Learning》(2026 Fall) 课程讲义整理的中文精读复习资料。
> 每一章一个独立 HTML 文件，含完整目录；算法配图解 + 可运行 Python 实现；
> LLM 章节补充先进架构与技术报告细节；具身智能章节附论文导读。

## 快速开始

直接双击打开 `site/index.html`（或拖入浏览器）即可，**无需联网、无需启动服务器**。
所有样式、脚本、字体、图片都是本地文件，离线可用。

- 首页：`site/index.html` —— 章节导航、考点地图、使用说明
- 每章：`site/ch01.html` … `site/ch08.html`，以及 `site/appendix-gpu.html`
- 考前速查：`site/cheatsheet.html`
- 建议先读 `site/ch08.html`（考点串讲）建立全局，再按章精读

## 目录结构

```
exam/
├── site/                      # 交付物：静态站点（全部为本地资源）
│   ├── index.html             # 首页
│   ├── ch01.html … ch08.html  # 第 1–8 章
│   ├── appendix-gpu.html      # 附录：GPU / MUSA / AI 算力（客座讲座）
│   ├── cheatsheet.html        # 考前速查
│   └── assets/
│       ├── css/site.css       # 站点样式
│       ├── js/site.js         # 目录生成、代码复制、图片放大等
│       ├── vendor/            # KaTeX（公式）、highlight.js（代码高亮）
│       ├── slides/            # 原讲义逐页渲染图（图注"原讲义第 N 页"的来源）
│       └── img/               # 各章自制示意图
├── _extract/                  # 讲义 PDF/PPTX 的文本抽取结果（制作素材）
├── _tools/                    # 制作工具与规范
│   ├── GUIDE.md               # 内容制作规范（模板/组件/图片/QA）
│   ├── TEMPLATE.html          # 章节模板
│   ├── qa_site.py             # 站点检查脚本
│   ├── crop_slide.py          # 从讲义页面截图裁剪局部图
│   ├── render_slides.py       # 重新生成讲义页面图
│   └── figs/                  # 绘图风格与示例脚本
└── _qa/                       # 检查截图（可忽略）
```

原始讲义 PDF 位于本目录根下（Lecture 1/2/3/4/7/8/9/12 及两份客座讲座材料）。

## 章节对应

| 文件 | 对应讲义 | 主题 |
|---|---|---|
| `python-basics.html` | 无（补基础） | Python / NumPy 速成与代码导读（零基础） |
| `ch01.html` | Lecture 1（190 页） | 深度学习导论、机器学习基础与模仿学习 |
| `ch02.html` | Lecture 2（143 页） | 神经网络与反向传播 |
| `ch03.html` | Lecture 3（107 页） | CNN、Transformer 与计算机视觉 |
| `ch04.html` | Lecture 4（134 页） | 大语言模型与基础模型（+ 先进架构技术报告补充） |
| `ch05.html` | Lecture 7（128 页） | 人形机器人与全身智能（+ 论文导读） |
| `ch06.html` | Lecture 8（84 页） | 负责任的人工智能 |
| `ch07.html` | Lecture 9（138 页） | 具身系统中的世界模型（+ 论文导读） |
| `ch08.html` | Lecture 12（50 页） | 课程总结与考点串讲 |
| `calc-examples.html` | 全课程 | 计算题算例专项：多分类交叉熵等 42 个逐步算例 |
| `appendix-gpu.html` | 客座讲座（38+28 页） | GPU 并行计算、MUSA 与 AI 算力 |
| `cheatsheet.html` | 全课程 | 考前速查：公式、对比、易错清单 |

## 交付规模

- 12 个 HTML 文件：8 章精读 + 1 份 Python 速成 + 1 份计算题算例专项 + 1 份 GPU 客座讲座附录 + 1 份考前速查（外加首页）
- 正文约 **19.8 万字**中文；**240+ 张图**（自制示意图 + 原讲义页对照）；**92 段可运行 Python**（每段都配「代码导读」）；**94 个逐步算例/推导**（专项页 44 个 + 各章内联 50 个）
- 覆盖讲义 **1012 页**（Lecture 1/2/3/4/7/8/9/12 + 两份客座讲座），逐页要点均有讲解
- 全部图片、公式（KaTeX）、代码高亮（highlight.js）均已本地化，**完全离线可用**
- 代码片段均已抽取实测可运行（numpy / PyTorch；CUDA/MUSA 为参考代码并标注不可直接运行）

## 阅读与复习建议

0. **Python 不熟**：先看 `python-basics.html`（30–60 分钟）；之后每章代码块下面都有「代码导读」说明这段在做什么、输入输出形状与关键行；
1. **先全局**：`ch08.html` 的考点串讲 + `cheatsheet.html` 的速查表；
2. **再逐章**：按 `ch04 → ch07 → ch05 → ch02 → ch03 → ch01 → ch06` 的顺序精读（按考试权重）；
3. **抓考点**：每节末尾的「考点提示」色块 + 本章小结表；
4. **算一遍**：用 `calc-examples.html` 的 44 个专项算例/推导（加上各章内联的 50 个，共 94 个）遮住答案自测（多分类 CE、参数量/FLOPs、LoRA/KV cache、DPO/PPO 等）；
5. **动手**：复制代码到本地跑一遍（numpy / torch 环境已具备）；
6. **对照原 PPT**：图注中的「原讲义第 N 页」可在 `site/assets/slides/<章节>/pNNN.jpg` 找到原图。

## 标注约定

- 正文讲解：基于讲义内容的翻译与展开；
- 「补充 / 延伸 / 论文导读」色块：课外补充内容（最新模型、论文、扩展推导），与考试原文区分；
- 「考点提示」：可能的考法、易错点、必须记住的结论；
- 论文信息以讲义与公开技术报告为准；个别 2026 年新论文无法检索时会注明「据课程讲义」。

## 重新生成/维护

- 检查全站结构：`python _tools/qa_site.py`
- 重新渲染讲义页面图：`python _tools/render_slides.py`
- 从讲义页裁剪局部图：`python _tools/crop_slide.py <章节> <页码> <x0> <y0> <x1> <y1> <输出路径>`
- 新的自制图：在 `_tools/figs/` 下用 `mplstyle.py` / `diagram_utils.py` 绘图，输出到 `site/assets/img/<章节>/`

## 说明

本资料仅供个人期末复习使用，不用于任何商业用途。
讲义及其中引用的论文版权归课程团队与原作者所有。


