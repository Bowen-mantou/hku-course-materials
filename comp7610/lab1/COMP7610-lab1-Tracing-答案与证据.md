# COMP7610 Lab1 — BTC Peel Chain Tracing 答案与链上证据

> 数据源:blockstream.info / mempool.space 公共 API(2026-09-14 拉取,链上数据不可篡改)
> 所有金额单位为 sats(1 BTC = 10^8 sats)
> 注:此 lab 原始出处为 HKU **FITE7409**「BTC Tracing Lab — Scam Tracing Case」(Dr. Brian Qin, 2025 春,课堂工具 ARKHAM);lab 讲义中 scammer 地址 = bc1qagukvwp7xcvtydfh5fzhtaqe6nm6elt9lcmank,与本追踪一致。

---

## 完整的 Peel Chain 结构(从 scammer 地址 bc1qagukvwp7… 开始)

**Scammer 地址:`bc1qagukvwp7xcvtydfh5fzhtaqe6nm6elt9lcmank`**(600,690,259 sats ≈ 6.007 BTC)

### Round 1:change-only 追踪(每题证据)

| # | 交易 | 时间(UTC) | 输入(change 来源) | 输出:change | 输出:peel |
|---|---|---|---|---|---|
| 1 | 253f0a3c… | 2024-10-25 10:24 | bc1qagukvwp7… 600,690,259 | **bc1qvqzwqr75… 599,201,637** | bc1q82d452… 1,483,892 (≈$1,000) |
| 2 | ab1be16d… | 2024-10-27 00:26 | bc1qvqzwqr75… 599,201,637 | **bc1qmlq6247… 596,239,019** | bc1qvyzrg0u… 2,962,195 (≈$2,000) |
| 3 | 2bd8a68e…(=第 2 题交易) | 2024-11-06 13:12 | bc1qmlq6247… 596,239,019 | **bc1q2j39u… 582,765,171** | bc1qw3n353… 13,473,284 (≈$10,000) |
| 4 | 16a00c26… | 2024-12-09 | bc1q2j39u… 582,765,171 | **bc1q06449q… 582,759,449** | bc1qnm78q7… 5,017 (≈$5) |
| 5 | 86e37b87… | 2024-12-09 10:41 | bc1q06449q… 582,759,449 | **bc1q2k26gts… 582,245,048** | bc1qq8mvf7… 512,991 (≈$500)(=第 5 题地址) |
| 6 | 62455fd1… | 2024-12-09 16:00 | bc1q2k26gts… 582,245,048 | **bc1qp7kevwr… 571,982,210** | bc1qg36j9… 10,261,992 (≈$10,000)(=第 6 题地址) |

**链终点:`bc1qp7kevwrp5dyxy3vvfu454lk5rn8ckmkgp59r9h` 持有 571,982,210 sats(≈5.72 BTC),截至 2026-09 从未花费。**

每个 change 地址均为「1 笔收款 + 1 笔花费」,链完全线性,无分叉。

### Round 2:peel 资金流向

| peel 地址 | 收到 | 转发交易 | 目的地 |
|---|---|---|---|
| bc1q82d452… | 1,483,892 | e70a4326… (10-25) | bc1qh54ysh… 1,437,426 + 36nSHdcA… 45,756 (P2SH) |
| bc1qh54ysh… | 1,437,426 | ea292928…(10-26,=第 3/4 题交易) | **3LkPqgJ… 1,432,515 (P2SH)** + bc1qcwmg3… 4,343 (change) |
| bc1qvyzrg0u… | 2,962,195 | cfbbff55… (10-27) | **3LkPqgJ… 2,965,142 (P2SH)** + dust 976(合并了 bc1qcwmg3 的 4,343 零钱) |
| bc1qw3n353… | 13,473,284 | 08c4103e… (11-09) | bc1qxnq89n… 11,896,176 + **3LkPqgJ… 1,577,244 (P2SH)** + dust 976 |
| bc1qq8mvf7… | 512,991 | 1f3604e2… (12-09) | **bc1qy2a80x… 512,044** |
| bc1qg36j9… | 10,261,992 | c228c12e… (12-10) | **bc1qy2a80x… 4,123,783** + **bc1q7e6nxf… 6,137,504** |

### 关键观察
1. **3LkPqgJUPnBxwr3p2X1u41q9eS6R4bpSDH(P2SH)被 3 个不同 peel 分支复用** = 经典交易所入金地址复用信号;
2. **bc1qy2a80x… 被第 5、6 题两个 peel 复用** = 同一信号;
3. **peel 金额都是整数美元**(≈$1,000 / $2,000 / $10,000 / $500 / $10,000 / $5)= Round Amounts 启发式的证据(第 2 题答案)。

---

## 逐题答案

### Q1:change-only 追踪后,还有多少个 unhosted 地址持有剩余资金?
**答案:B. 1**
- change 链完全线性:bc1qagukvwp7 → bc1qvqzwqr75 → bc1qmlq6247 → bc1q2j39u → bc1q06449q → bc1q2k26gts → **bc1qp7kevwr**(终点)
- 除终点外每个 change 地址余额为 0(1 收 1 花,全额花费)
- 剩余资金 571,982,210 sats 全部在唯一地址 bc1qp7kevwrp5dyxy3vvfu454lk5rn8ckmkgp59r9h,且从未花费(unhosted = 自托管地址)

### Q2:交易 2bd8a68e… 中 bc1q2j39u… 收到 change,用的哪个启发式?
**答案:B. Round Amounts**
- 该交易输出:bc1q2j39u… 582,765,171 sats + bc1qw3n353… 13,473,284 sats
- 两个输出都是 v0_p2wpkh(bech32)→ 排除 D. Address Type
- change 在 vout[0]、其他跳的 change 在 vout[1] → 排除 C. Output Order(位置不一致)
- 两个地址当时都是新地址 → 排除 A. Address Reuse
- **peel 金额 13,473,284 sats ≈ $10,000(2024-11-06 13:12 UTC, BTC ≈ $74,220 时恰好 $10,000)**;change 582,765,171 ≈ $432,500,非整数 → 整数金额识别出 peel,另一输出为 change
- 整条链的 peel 都是整数美元:$1,000 / $2,000 / $10,000 / $500 / $10,000 / $5(按当时 BTC 价格换算),这是 scammer 的行为签名

### Q3:交易 ea292928… 中哪个是 change?
**答案:a) bc1qcwmg3kkpw4wps26vn25klu7xs7vnha8fqs9dfu**
- 输出:bc1qcwmg3… 4,343 sats(v0_p2wpkh)+ 3LkPqgJ… 1,432,515 sats(P2SH)
- 验证:bc1qcwmg3 的 4,343 sats 在 1 天后(cfbbff55…)作为输入被合并扫走 = 典型 change UTXO 行为;3LkPqgJ 是交易所入金地址(3 次复用)

### Q4:第 3 题用的哪个启发式?
**答案:D. Address Type**
- 输入 bc1qh54ysh… 是 v0_p2wpkh(bech32)
- change 输出 bc1qcwmg3… 同为 bech32(与输入同类型);付款输出 3LkPqgJ… 是 P2SH(3 开头,不同类型)
- 「change 与输入地址类型一致」= Address Type 启发式

### Q5:bc1qq8mvf7… 中的 peel 资金,目的地址是?
**答案:bc1qy2a80x84092eud3hqh2lnk5k22y2mjfhmykvfq**
- 交易 1f3604e2…:bc1qq8mvf7…(512,991)→ bc1qy2a80x… 512,044(差额 947 sats = 手续费)

### Q6:bc1qg36j9… 中的 peel 资金,列出所有目的地址(忽略 <1 USD)?
**答案:**
1. **bc1qy2a80x84092eud3hqh2lnk5k22y2mjfhmykvfq** — 4,123,783 sats(≈$4,000)
2. **bc1q7e6nxf4lhachly76xswt6csvxjrdcyj3mexwp2** — 6,137,504 sats(≈$6,000)
- 交易 c228c12e…:10,261,992 sats 分成上述两路,均远大于 1 美元,无 <1 USD 目的地

### Q7:诈骗资金的最终目的地是哪些?(多选)
**已确认:Binance(B 选项)✓**

证据链(铁证):
- Q5/Q6 的 peel 资金汇入 `bc1qy2a80x84092eud3hqh2lnk5k22y2mjfhmykvfq`(512,044 + 4,123,783)和 `bc1q7e6nxf4lhachly76xswt6csvxjrdcyj3mexwp2`(6,137,504)
- bc1q7e6nxf → bc1quxzdkz6q9… → 回流 bc1qy2a80x(6,027,834)
- bc1qy2a80x 在 2025-2026 年以单笔 9.5~45.6 BTC 分批归集到 **bc1qm34lsc65zpw79lxes69zkqmk6ee3ewf0j77s3h**
- **bc1qm34lsc = Binance 热钱包**:230 万+笔交易、余额约 1 万 BTC、出现在 Binance 2022 年储备金证明(PoR)文件中、被美国联邦法院记录引用为 Binance 地址(2026-08 有 6,494 BTC 巨鲸 23/25 笔出金汇入该地址的新闻)
- 反向佐证:该地址 2023 年也是链上游中枢(ac96d549 混币归集 → bc1qm34lsc 206 BTC → 流出 → 最终到 scammer 地址)——scammer 用 Binance 存取款做洗钱中转

**其余支线(agent 识别中)**:
- 3LkPqgJUPnBxwr3p2X1u41q9eS6R4bpSDH(P2SH,3 次入金,巨量交易)→ 归集到 bc1qempaxk…(v0_p2wsh)/1BeCTc7z…/3CFS4tGB…/1Ey7eTHT…
- 36nSHdcAhyLPNMUCvWPb8WE2NuAwPJ3ibz(45,756)→ 3f3a3383(数百笔 8k-250k sat 小额归集)→ 3AhWiMt7… → 39M8kgdg… → 3EkvAVna…(69.28M P2SH)
- bc1qxnq89n83p69wux7enq3zlv49ghch8h63xalag2(11,896,176)→ bc1qdj6vkcj… → bc1q0x43vm… → 1NeUDb3NC… + bc1quut3uk…
- (dust:bc1qnm78q7… 5,017 ≈ $5;bc1qgfuugzt… 976 ≈ <$1)

候选选项:BitPay / Binance✓ / CoinPayments / Coinbase / CoinGate / Cryptomus / Kraken / Settle Down / Paxful

**最终判定(Q7 答案)**:
- **B. Binance ✓ 确定**(三条独立证据,见下)
- **C. CoinPayments(高度可能,行为匹配)**:3LkPqgJ 及其转发地址同属一个无公开标签的运营方(WalletExplorer 钱包 0000144822,757 万笔交易,2018 至今活跃)——一次性收款地址 + 数百个 ~141,000 sats(≈$100)均匀小额 + 批量归集 + 39 输出批量「发薪」式付款,与支付处理器行为一致;已排除 BitPay(35 万笔)、Paxful(16.8 万笔,无 2-of-3 托管特征)、Cryptomus(2022 年才成立,钱包 2018 年起活跃)、Binance(是交易对手而非本人)、Kraken(标签钱包不符);CoinGate/Coinbase 无法证实。CoinPayments 是唯一标签钱包存在且行为最接近的候选
- **G. Kraken:⚠️ 仅在案件上游出现**(混币线程资金来源侧:33UB1z/33VQ4Kx 为 Kraken 标注地址,收到 1599.99 BTC 扇出)——是资金**来源**而非 scam 资金的**最终目的地**;若老师把整个案件上下游都算入,则也要选
- **H. Settle Down:查无此实体**(多轮检索无结果,疑似干扰项/误记)
- 支线 b(36nSHdcA → 钱包 00001abcaeb15e08)与支线 c(bc1qxnq89n → … → 钱包 0000001bce8b8aa0,与 3LkPqgJ 出账同池)均汇入同一批超大无名钱包体系,公开标签无法点名

**Binance 的三重独立确认**:
1. bc1qm34lsc 出现在 Binance 2022 储备金证明(PoR)中,并被美国联邦法院记录引用为 Binance 地址;
2. BitInfoCharts 将 bc1qm34lsc 标注为「Binance-wallet」;
3. 行为特征:230 万+笔交易、约 1 万 BTC 余额、批量归集模式 = 交易所级热钱包。

**上游背景(非 peel 终点,但可能出现在 lab 案例全景中)**:2024-03-05 上游混币线程 ae5d401eba67323275296e14eb38cfc2b9882a85bbf74adf15420182db94159c(2 入 667 出,~14.9 BTC)← 148 输入归集 9147fdcd ← **33UB1zVipqDkzibpKKYFFLTpdw1uCRUG5V(Kraken 标注)** ← 1Kr6QSydW9bFQG1mXiPNNu6WpJGmUa9i1g(Bitfinex 热钱包)← 3JZq4atUahhuA9rLhXLMhhTo133J9rF97j(Bitfinex 冷钱包,~2.3 万 BTC)。同一 7935680a 扇出还向 **33VQ4KxRJWJruC2UXJ4PWKr8jNRtViPwYU(Kraken 标注)** 发送 1599.99 BTC。**注意:这是资金上游(来源),不是 scam 资金的最终目的地**——除非 lab 把整个案例(含上游)都算作「scammed funds 的最终目的地」。

---

## 上游背景(不在考题内,供理解)

scammer 地址 bc1qagukvwp7 的资金来源:dfd9fb73…(合并 bc1qf2p8wlm… 420M + bc1qgk7dq7qz… 180.7M)→ 上游经 8d4a4ae7 → d87ef144 → cc34b349 → ee6bd46c → ac96d549(60+ 输入的混币)→ ae5d401e(600+ 输出的 mixer)→ … → 可回溯到 2016-11-07 的交易 1b8fe62a…(受害者资金汇集,输入地址 19TjRgDyg…)。2017 年期间 scammer 以 0.25/0.5 BTC 整数 peel 持续洗钱(重复收款地址 1Ji8nxpZg…、1KpWMwc3…、1MfKeDwq…)。

> ⚠️ Q7 与实体映射待定;Q2 若课程对「Temporal Analysis」有特殊定义(change 持有 33 天才花 vs peel 3 天转出)可能改选 E,但 Round Amounts 的美元整数模式证据最强。
