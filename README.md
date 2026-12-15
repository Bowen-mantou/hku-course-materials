# HKU Course Materials · 港大课程复习资料与作业

Personal study notes, review materials, and assignments for courses I took at **The University of Hong Kong (HKU)** — open-sourced for sharing and reference.

个人在港大课程中整理的中文复习资料、考试笔记、作业代码与课程项目。内容全部由本人原创整理(老师课件、录屏、往年原卷原文件、组员作品不含在内),供学习交流使用。

> ⚠️ **免责声明**:本仓库为个人学习笔记与作业,**非官方课程材料**;所涉课程名称、课件内容、引用图片与数据的版权归 HKU 及课程讲师/原作者所有。请勿将本仓库内容直接用于课程作业提交;引用请遵守课程学术诚信规定。如版权方要求,可联系删除。

---

## 📚 课程一览

| 目录 | 课程 | 内容 |
|---|---|---|
| [comp7409](./comp7409/) | **COMP7409A Machine Learning and Financial Trading**(机器学习与金融交易) | 课程讲义(补课版)、课堂录像精读、**考前复习资料**(速成讲义/考场小抄/模拟卷/真题复核)、3 次作业(欺诈检测、股价预测、RL 交易) |
| [comp7606](./comp7606/) | **DASC7606C / COMP7606 Deep Learning**(2026 Fall) | 期末复习精读站(离线 HTML)、12 小时速成讲义、双语小抄、Assignment 1 讲解、T3 项目(ManiSkill × Diffusion Policy) |
| [comp7610](./comp7610/) | **COMP7610 Introduction to Web3 and Blockchain** | Lab 1 交易追踪(UTXO/ETH 分析)、Lab 3 链上系统(ClubToken + CampusMemo Hardhat 项目、报告、截图) |
| [python-workshop](./python-workshop/) | Python Workshop Exercises (2026) | 3 道练习题解答 |

---

## 🗂 仓库结构

```text
hku-course-materials/
├── comp7409/
│   ├── README.md
│   ├── notes/                 # 课程讲义 + 课堂录像精读(含 LaTeX 源码包)
│   ├── exam-review/           # 考前复习资料(中文,含考场小抄/模拟卷/真题逐题复核)
│   └── assignments/
│       ├── a1-fraud-detection/   # Fraud Detection (notebook + data)
│       ├── a2-stock-prediction/  # Stock Price Prediction (notebook + data)
│       ├── a3-rl-trading/        # RL Trading (notebook + data)
│       └── reports/              # 三次作业的复盘报告
├── comp7606/
│   ├── README.md
│   ├── exam-review/           # 期末复习(PDF/DOCX + 离线复习站点 site/index.html)
│   ├── assignment1/           # 作业 1 讲解与辅助脚本
│   └── project-t3/            # COMP7606 T3: ManiSkill × Diffusion Policy(代码+文档)
├── comp7610/
│   ├── README.md
│   ├── lab1/                  # 交易追踪答案与证据(UTXO peeling / ETH)
│   └── lab3/                  # 链上系统: Solidity 合约、报告、截图、部署指南
├── python-workshop/           # Python workshop 练习解答
├── LICENSE                    # CC BY-NC-SA 4.0(笔记/资料)
└── LICENSE-CODE               # MIT(程序代码)
```

---

## 说明与边界

- **只包含本人原创内容**:不含课程录屏、老师课件原始 PDF、往年原卷原文件、组员/同学作品、同伴评估表。
- **已脱敏**:个人学号、姓名等身份信息已替换为 `[redacted]`;含个人身份信息的原始提交 PDF 未纳入仓库。
- **不含密钥**:构建仓库时已排除含 API key 的本地配置文件(请勿在此类文件里放真实密钥)。
- 部分资料由课堂内容整理、引用图片/数据版权归原作者,仅供个人学习。
- 作业代码仅作学习参考 —— **请勿照抄提交**,请遵守你所在课程的学术诚信规则。

## License

- 笔记、总结、报告、截图等资料:**CC BY-NC-SA 4.0** — 详见 [LICENSE](./LICENSE)
- 程序代码(`.py` / `.js` / `.sol` / `.ipynb` 等):**MIT** — 详见 [LICENSE-CODE](./LICENSE-CODE)

## 联系

GitHub: [@Bowen-mantou](https://github.com/Bowen-mantou)
