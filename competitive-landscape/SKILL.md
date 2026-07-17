---
name: competitive-landscape
description: >-
  产业环节/产品品类的竞争格局与玩家图谱 skill。输入一个具体的产业环节或产品类
  (如"蓝牙音频SoC""割草机器人""动力电池""GPU""车载激光雷达"),通过联网检索输出
  五个维度:①各玩家市占率(含口径、集中度 CR3/CR5、份额变迁)②各玩家技术路径
  (路线定义、谁在哪条路线、代际差)③各玩家发展情况(营收规模/增速/盈利/动能标签)
  ④发展历史(产业时间线+玩家关键节点)⑤未来趋势(驱动力、受益者/受损者、观察项)。
  产出 markdown 报告 + landscape.json + 深色仪表盘 HTML。触发词:"XX的主要玩家",
  "XX竞争格局", "XX市占率", "XX有哪些厂商/玩家", "XX的技术路线之争", "XX格局分析",
  "who are the main players in X", "X market share landscape", "competitive
  landscape of X"。不做:全链条逐环节打分找投资标的(用 value-chain-investing)、
  BOM拆解/采购视角(用 supply-chain-analysis)、单公司深度财务(用
  financial-report-analysis)、用户需求视角(用 consumer-electronics-user-needs)。
---

# Competitive Landscape — 竞争格局 / 玩家图谱

回答一个问题:**这个环节/品类里,牌桌上坐着谁,谁在赢,靠什么赢,接下来会怎么变?**

与近亲 skill 的划界(不要跑错):

| 你想要的 | 用哪个 skill |
|---|---|
| 一条产业链逐环节打分、找价值捕获点和投资标的 | value-chain-investing |
| 一款产品的 BOM、上游图谱、采购/卡脖子视角 | supply-chain-analysis |
| **一个环节/品类内部,玩家层面的横切面**(份额/路线/经营/历史/趋势) | **本 skill** |
| 单家公司的深度财务 | financial-report-analysis 系列 |

本 skill 可独立使用,也常作为 value-chain-investing S5(选公司)或硬件品类研究的
前置弹药库。

## 输入契约

输入 = 一个**环节级或品类级**的对象,粒度要能在一张桌子上摆下 5–12 个玩家:

- 合适:蓝牙音频SoC、割草机器人、动力电池、数据中心GPU、车载激光雷达、光模块
- 太宽("半导体""新能源"):先列出子环节菜单让用户选一个,再继续
- 太窄(某家公司的某款产品):建议转 consumer-electronics-user-needs 或财报系列

默认地域口径 = **全球**;若该品类实质是区域市场(如中国割草机器人内销 vs 出海),
在 P0 明确声明并在报告口径处标注。用户指定地域时以用户为准。

## Pipeline — P0 → P6 顺序执行

每步产出写入 landscape.json 对应字段(schema 见下)。原则与财报系列一致:
**代码是哑的**(只校验+渲染),全部检索、判断、填数由调用方 LLM 完成。

### P0 — 定界与口径

一句话说清:分析对象是什么、不含什么(如"TWS/穿戴用蓝牙音频主控 SoC,不含
BLE 数传芯片")、地域口径、`as_of` 月份。**先定份额口径 `share_basis`**:
出货量/营收/产能/装机量——不同口径排名可能完全不同(动力电池按 GWh 装机 vs
按营收,宁德时代与比亚迪的差距不一样),报告里所有份额必须同口径,混用必须标注。

### P1 — 玩家盘点与市占率

先把牌桌坐满:主要玩家 5–12 家,不满 5 家说明定界太窄,超 15 家取份额前 12 并
把长尾并为"Others"。每家给 `tier`(leader/challenger/niche/entrant)和一句话定位。

份额数据纪律:
- 首选权威 tracker 的榜单(Counterpoint/Canalys/IDC/SNE Research/Yole/
  TrendForce/高工/EVTank 等,视品类),**注明年份与口径**;
- 至少两个来源交叉;两源差 >5pct 时都记下来,报告里写区间不写假精度;
- 能拿到 2–3 年的份额序列就填 `share_history`——**份额的一阶导比水平值信息量大**;
- 算 CR3/CR5,判断集中度在收敛还是发散(`concentration.trend`)。

私营/未上市玩家(如大疆、Anker 早年)照常入表,`listed: "private"`,不因没有
财报就漏掉牌桌上的人。

### P2 — 技术路径

这是本 skill 区别于普通市场调研的硬核部分。三步:

1. **找出这个品类的路线分歧轴**(1–3 条)。参考 `reference/route_playbook.md`
   的分轴方法与实例(蓝牙SoC:自研核 vs ARM授权×集成度;动力电池:化学体系×
   结构创新;割草机器人:导航方案;GPU:架构×软件生态)。
2. 把每个玩家钉到路线上(`players[].tech`),标注代际位置(领先一代/同代/落后)。
3. 对每条路线给 `maturity`(mainstream/emerging/legacy)和 `outlook`——
   这条路线是正在赢、僵持、还是被淘汰?路线判断直接喂给 P6 趋势。

> 铁律:**份额是滞后指标,路线是领先指标。** 用份额判断现在,用路线判断将来;
> 两者背离的玩家(份额高但押错路线)是格局变化的震中,报告里必须点名。

### P3 — 发展情况(经营态势)

每家玩家拉:营收规模(该业务口径优先,拿不到就公司口径并标注)、最近 1–2 年
增速、毛利率(能拿到就拿)、趋势注记。给出 `momentum` 标签
(rising/holding/declining)+ 一句 `momentum_why`。

- 增速要和**品类大盘增速**对照:大盘 +30% 里的 +10% 是在丢份额,不是在成长。
- 上市公司优先用财报/业绩会实数(Tier A);私营公司用融资轮次、招股书、
  权威媒体估算,置信度如实标 low。
- 美股公司可用 LLMQuant `sec_filing_*` 快速核验(增强项,非默认路径)。

### P4 — 发展历史

两层:
- **产业时间线** `timeline`:8–15 个改变格局的节点(技术突破、标准落地、
  头部进入/退出、政策、价格战),每条写 `why_it_matters`——不是编年史,
  是"格局为什么长成今天这样"的因果链。
- **玩家小传** `players[].history`:每家 3–6 条(创立/切入该品类/关键跃迁),
  重点写"它是怎么拿到今天位置的"。

### P5 — 未来趋势

在 P2 路线判断 + P3 动能 + P4 因果链之上,给 3–6 条趋势,每条必须落到
**谁受益、谁受损**(`beneficiaries`/`at_risk`,点玩家的名),加 `horizon`
(1-2y/3-5y)和置信度。禁止"行业将持续增长"式的正确废话——趋势必须是
**会改变排名的力量**。另给 `watch_items`:3–5 个可验证的观察信号
(如"某厂商 2nm 流片是否量产""某标准 2027 冻结")。

### P6 — 综合判断

`bottom_line`:3–5 句话收束——格局属于哪种(一超多强/双寡头/战国),正在
被什么力量改变,12–36 个月最可能的排名变化。这是整份报告的"电梯答案"。

## 数据与证据纪律

沿用房子风格(与 supply-chain-analysis 一致):
- 每个定量结论挂 `source_ids`(指向 `sources[]` 的编号)+ `confidence`
  (high/med/low),HTML 渲染成 [n] 脚注 + 置信度徽章。
- 来源分层:公司财报/招股书/权威 tracker/头部券商 = A;主流财经媒体/业绩会
  纪要/行业协会 = B;自媒体/论坛(知乎/雪球/substack) = C(只用来找线索,
  须经 A/B 确认,否则标 estimate)。
- **中英文来源混用,英文源占比 ≥50%**(全球品类不能只看单一市场的媒体)。
- 每个 source 记 `tier` 和 `date`;全局记 `as_of`。份额类数据超过 18 个月
  视为陈旧,必须在报告中标注。
- 检索 playbook:`reference/search_strategy.md`。

## 输出产物(默认写到运行目录的 output/,用户另有指定则从之)

1. `<品类>_landscape.json` — 结构化脊柱(schema 见下),LLM 检索后填写。
2. `python scripts/render.py <landscape.json>` — 渲染深色仪表盘 HTML:
   份额条形图、增速×份额气泡图、技术路线卡、时间线、趋势卡、玩家档案、
   [n] 脚注证据链。渲染前脚本会做 schema 轻校验,缺失字段优雅降级。
3. `<品类>_report.md` — 叙事版报告(五个维度各一节 + bottom line),
   供粘贴/归档;结论与 JSON 一致,不另起炉灶。

## landscape.json schema

```json
{
  "segment": "蓝牙音频SoC",
  "scope_note": "全球;TWS/穿戴蓝牙音频主控,不含BLE数传",
  "as_of": "2026-07",
  "share_basis": "shipments|revenue|capacity|installed_base",
  "market": {
    "size":   {"value": "", "period": "", "source_ids": [1], "confidence": "high|med|low"},
    "growth": {"value": "", "pct": null, "source_ids": [], "confidence": ""},
    "concentration": {"cr3": "", "cr5": "", "trend": "concentrating|stable|fragmenting", "note": ""}
  },
  "players": [{
    "name": "", "ticker": "", "listed": "US|A|HK|TW|JP|private|subsidiary",
    "hq": "", "tier": "leader|challenger|niche|entrant",
    "one_liner": "一句话定位",
    "share": {"pct": 30.0, "period": "2025", "evidence": "", "source_ids": [], "confidence": ""},
    "share_history": [{"period": "2023", "pct": 25.0}],
    "tech": {"route": "路线名(与tech_routes[].name一致)", "position": "领先一代|同代|落后",
             "note": "", "source_ids": []},
    "biz": {"revenue": "", "period": "", "growth_yoy": "+12%", "growth_pct": 12.0,
            "margin": "", "trend_note": "", "source_ids": [], "confidence": ""},
    "history": [{"year": 2014, "event": ""}],
    "momentum": "rising|holding|declining",
    "momentum_why": ""
  }],
  "tech_routes": [{
    "name": "", "description": "", "players": [""],
    "maturity": "mainstream|emerging|legacy", "outlook": "", "source_ids": []
  }],
  "timeline": [{"year": 2016, "event": "", "why_it_matters": ""}],
  "trends": [{
    "trend": "", "driver": "", "beneficiaries": [""], "at_risk": [""],
    "horizon": "1-2y|3-5y", "confidence": "", "source_ids": []
  }],
  "watch_items": [""],
  "bottom_line": "3-5句格局判断",
  "sources": [{"id": 1, "label": "", "url": "", "tier": "A|B|C", "date": "2026-05"}]
}
```

约定:`share.pct` / `biz.growth_pct` / `market.growth.pct` 是**数字**(气泡图
及大盘增速参考线要用),拿不到确数就填 null 并在文字字段写区间;"Others" 作为
一个 name="Others" 的玩家条目参与份额但不进气泡图。

## 五条铁律(每次运行都带着)

1. **同口径才可比**:份额必须声明 basis+年份,混口径必须标注。
2. **份额滞后,路线领先**:份额高+路线错 = 格局震中,必须点名。
3. **增速对照大盘**:低于大盘的正增长是在丢份额。
4. **牌桌要坐满**:私营巨头不因没财报而缺席。
5. **趋势必须改变排名**:落不到"谁受益谁受损"的趋势不写。

## Reference files

- `reference/search_strategy.md` — 来源分层、置信度、五个维度各搜什么。
- `reference/route_playbook.md` — 怎么找一个品类的技术路线分歧轴,含四个实例。
