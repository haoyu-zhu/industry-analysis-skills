# 检索策略：权威报告优先 · 中英双语 · 英文≥50%

> 本 skill 的数据全部联网检索权威报告获得。**硬性要求：英文权威源占比 ≥ 50%。**
> 每个关键数字至少 1 个出处;关键结论尽量中英各 1 源互证。

## 权威源白名单（按可信度，英文为主）

### 英文（应占检索量 ≥ 50%）
- **市场/份额/出货**：Counterpoint Research、Canalys、IDC、Omdia、TrendForce
- **拆解/BOM 成本**：TechInsights、iFixit、Fomalhaut Techno Solutions
- **元器件/半导体/MEMS/传感器**：Yole Group、TrendForce、SemiAnalysis
- **供应链/供应商关系**：DigiTimes、Nikkei Asia、Bloomberg (Supply Chain)、Reuters
- **公司财务（毛利/分部）**：公司 IR、SEC EDGAR(10-K/20-F)、年报 PDF
- **政策/管制**：BIS Entity List、EAR、官方公告

### 中文（≤ 50%，作互证与本土补充）
- **机构/咨询**：CINNO、群智咨询 Sigmaintell、洛图科技 RUNTO、潮电智库
- **券商研报**：中信/中金/国泰君安/天风/招商 等产业链与拆解报告
- **公司披露**：巨潮资讯(A股)、港交所披露易(港股)、招股书
- **垂直/新闻**：爱集微、芯流、52audio、充电头网、维库(参考级，需回证)

> 慎用：Statista、Grand View、MarketsandMarkets 等聚合市场报告——数字常虚高，仅作量级参考，需权威源回证。

## 检索式模板（每个节点都跑中英两版）

毛利：
- EN: `"<Company>" gross margin <year>` / `"<Company>" <segment> segment margin`
- CN: `<公司> <业务分部> 毛利率 <年份>`

BOM/拆解：
- EN: `<product> teardown bill of materials cost` / `<product> BOM cost breakdown TechInsights`
- CN: `<产品> 拆解 BOM 成本 物料清单`

供应商关系：
- EN: `<brand> <component> supplier` / `<brand> earbuds supply chain DigiTimes`
- CN: `<品牌> <部件> 供应商` / `<品牌> 供应链 招股书 前五大供应商`

话语权/集中度：
- EN: `<component> market share suppliers concentration` / `<component> top suppliers <year>`
- CN: `<部件> 市场份额 集中度 龙头`

国产替代/卡脖子：
- EN: `<component> China localization domestic alternative` / `<component> export control`
- CN: `<部件> 国产替代 国产化率` / `<部件> 卡脖子`

## 记录要求（写进证据库每条）
`source_type` · `source_ref`(机构名+报告名/链接+时点) · `lang`(中/英) · `confidence` · `scope`。
代码统计后在报告头显示英文源占比，**低于 50% 需补检索**。

## 受阻处理
用户为 Clash fake-IP，部分域名(如某些 .com.cn API)可能被拦。某源打不开 → 换白名单内其他源或换检索式，记录"未取到"，不卡死、不编数。
