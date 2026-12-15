# COMP7610 — Introduction to Web3 and Blockchain

HKU COMP7610《Web3 与区块链导论》课程的个人实验(lab)资料与代码。

## 内容

### `lab1/` — 交易追踪(Lab 1 / Lab 2)

- `COMP7610-lab1-Tracing-答案与证据.md` — UTXO/交易追踪分析的答案与证据
- `COMP7610-lab2-ETH-答案与证据.md` — ETH 交易分析答案
- `tx_analysis.json`、`dest_real_transfers.json`、`swap_dashboard.json` — 分析数据
- `mix_tx.json`、`mix_trace2.log`、`peel_fwd.log`、`peel_trace_2bd8_v2.log` — 追踪过程日志与交易数据

### `lab3/` — 链上系统(HKU Drone Club On-chain System)

课题:Club Token(CPT)+ Campus-Memo NFT,部署在 Sepolia 测试网。

| 路径 | 说明 |
|---|---|
| `solidity/` | Hardhat 项目:`contracts/CampusMemo.sol`、`contracts/ClubToken.sol`、`scripts/test_local.js`、`hardhat.config.js`、`package.json`、`README.md` |
| `report/report.html` | 实验报告(HTML);`report/screenshots/` 为报告截图 |
| `screenshots/` | 部署与交互过程的屏幕截图 |
| `addresses.md` | 相关合约/账号地址 |
| `部署操作指南.md` | 部署与操作步骤 |
| `assets/` | 合约/NFT 素材 |

## 使用

- 合约项目:`cd solidity && npm install && npx hardhat test`(需 Node;Sepolia 部署见 `部署操作指南.md`)。
- 报告:浏览器打开 `report/report.html`。

## 说明

- 个人实验内容;含个人身份信息的原始提交 PDF 与打包 zip 未纳入仓库。
- 组队课程项目(LivePass)按团队约定未在此仓库公开。
- 课程材料(作业说明、Tutorial 等)版权归 HKU/讲师所有。

## 免责声明

个人学习整理,非官方资料。请勿照抄作业;引用请遵守课程学术诚信要求。
