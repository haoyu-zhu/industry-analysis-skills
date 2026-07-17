# 检索与证据策略

本 skill 默认**联网检索驱动**——假设用户没有任何预置数据。格局判断的质量
上限就是证据质量,所以证据纪律是强制的。

## 证据记录(每个定量结论都要挂)

- `source_ids` — 指向 `sources[]` 的编号(一条结论可挂多个来源)。
- `confidence` — high / med / low。
- 数字带期间("2025 全年""Q1 2026"),份额带口径。

## 来源分层

| 层级 | 来源 | 置信度 |
|---|---|---|
| A | 公司财报/招股书/业绩会实数;权威 tracker(Counterpoint, Canalys, IDC, TrendForce, Yole, SNE Research, 高工GGII, EVTank, Omdia, Strategy Analytics);头部券商研报 | high |
| B | 主流财经/科技媒体(Reuters, Bloomberg, 财新, 36氪深度)、行业协会、业绩会纪要转述 | med |
| C | 自媒体、论坛(知乎/雪球/Reddit/substack)、无署名榜单 | low |

规则:
- 优先 A。C 只用来找线索,须经 A/B 确认,否则明确标 "estimate"。
- 份额数据**至少两源交叉**;两源差 >5pct 时报告写区间,不写假精度。
- **中英文混用,英文源 ≥50%**。全球品类只看中文媒体会系统性高估中国厂商,
  只看英文媒体会漏掉白牌/长尾。
- 每个 source 记 `tier` + `date`;份额数据 >18 个月视为陈旧,报告标注。

## 五个维度各搜什么

**P1 份额**
- `"<segment> market share 2025 2026"` + tracker 名(若知道该品类归谁覆盖:
  手机/TWS→Counterpoint/Canalys;半导体→TrendForce/Omdia;电池→SNE/高工;
  激光雷达/光电→Yole)
- `"<segment> 市占率 出货量 排名"`
- `"<segment> top vendors shipments ranking"`
- 找序列:同一 tracker 的前两年榜单,拼 share_history。

**P2 技术路径**
- `"<segment> technology roadmap"`、`"<segment> 技术路线之争"`
- `"<player> architecture / in-house vs licensed / chemistry / navigation approach"`
- 学术/专业媒体(IEEE Spectrum, SemiAnalysis, 艾邦, 电子工程专辑)对分轴最有用。

**P3 经营**
- 上市:`"<player> FY2025 revenue segment <业务名>"`,优先分部数据。
- 私营:`"<player> funding round valuation revenue"`、招股书。
- 大盘增速(对照用):`"<segment> market size CAGR forecast"`。

**P4 历史**
- `"<segment> history milestones"`、`"<player> 发展历程"`
- 反查关键节点:价格战/标准冻结/巨头进入退出的当年报道。

**P5 趋势**
- `"<segment> outlook 2027 2028"`、`"<segment> next generation technology"`
- 业绩会指引(guidance)是 Tier A 的前瞻信号;tracker 的 forecast 是 Tier A;
  自媒体的"颠覆论"是 Tier C,只能当线索。

## 检索预算参考

一次标准运行约 12–25 次检索:P1 份额 3–5 次、P2 路线 3–5 次、P3 每家玩家
1 次(头部 5–8 家足矣,长尾从榜单带出)、P4 历史 2–3 次、P5 趋势 2–4 次。
边际信息递减就停,不要为长尾玩家烧检索。

## 美股增强(可选)

美股玩家可用 LLMQuant `sec_filing_browse/read` 核验分部营收与增速,
`equity_historical_prices` 看市场对其定价的动量。是核验增强,不是默认路径。
