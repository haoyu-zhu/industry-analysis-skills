# 数据源清单 (data-sources.md)

消费电子市场数据"去哪找"的参考册。**开工搜数据前先扫一眼这里，按品类/地域/指标挑对源头**，别一上来就丢给搜索引擎。各阶段的"搜什么"见 research-playbook.md，本文件解决"从哪搜最权威"。

**通用原则**：优先一手与权威（机构原报告、上市公司财报、官方统计），聚合站和内容农场只当线索、不直接采信；每个数字记下来源 URL 备引用。机构完整报告多为付费，免费能拿到的常是新闻稿摘要——摘要里的数字可用，但要回标到发布机构。搜机构数据的技巧：官网搜 `press release` 或 `market share Q[季度] [年份] [品类]`，常能免费拿到关键数字。

---

## 0. 快速决策：按需求挑源

| 你要的 | 首选 | 备选/免费 |
|---|---|---|
| 国内手机出货量 | 中国信通院 CAICT（免费、官方） | Counterpoint、IDC China |
| 国内家电/彩电/显示 | 奥维云网 AVC、洛图科技 RUNTO | 国家统计局（宏观产量） |
| 全球手机/PC/平板/可穿戴份额 | IDC、Counterpoint、Canalys | 各家新闻稿、199IT 搬运 |
| 面板/显示/半导体 | Omdia、TrendForce、DSCC、TechInsights | — |
| 零售实销（欧美） | GfK/NielsenIQ（欧）、Circana 原 NPD（美） | — |
| 价格走势/历史价 | Keepa、CamelCamelCamel、PriceSpy | Google Shopping |
| 东南亚市场 | Canalys(SEA)、Shopee、Lazada | 新加坡 SingStat |
| 单点数字快速找 | Statista | 199IT、前瞻、头豹、Our World in Data |
| 一手出货/营收 + 增长归因 | 公司财报、招股书、SEC/港交所/巨潮 | 全部免费 |
| 具体型号真实销量 | 电商数据工具（见 §4） | 电商畅销榜 |
| 进出口/宏观产量/社零 | 中国海关、国家统计局、Eurostat | — |

---

## 1. 国际专业研究机构（付费为主，权威性最高）

出货量、市占率的行业标准来源。完整报告收费，但官网新闻稿/摘要免费、常够用。

- **IDC** (idc.com)——手机、PC、平板、可穿戴、AR/VR 等全品类季度出货与份额，最常被引用的基准。
- **Counterpoint Research** (counterpointresearch.com)——智能手机、可穿戴、IoT、零部件，月度更新快，含中国区。
- **Canalys**（已并入 Omdia, canalys.com）——渠道与出货数据，手机/PC/智能音箱/云；免费洞察较多，东南亚报告多。
- **Omdia** (omdia.com / omdia.tech.informa.com)——面板、显示、半导体最强，前身 IHS Markit。
- **TrendForce** (trendforce.com)——供应链、显示面板、内存定价，中国市场强。
- **DSCC** (displaysupplychain.com)——显示屏产业链深度。
- **Gartner** (gartner.com)——偏 IT 与企业级，也有 PC/手机大盘与宏观科技预测。
- **GfK / NielsenIQ** (gfk.com)——零售实销数据，欧洲与多地区；含原中怡康（中国家电）。
- **Circana**（原 NPD Group, circana.com）——美国零售销量追踪。
- **TechInsights**（含原 Strategy Analytics）——硬件拆解 + 市场数据，做 BOM/成本时有用。
- **Grand View / MarketsandMarkets / Mordor Intelligence / QYResearch**——市场规模与 CAGR 预测，覆盖品类广；**预测口径要交叉验证、别单点采信**（这些源在前几次试跑里就出现过同品类差数倍的情况）。

---

## 2. 中国本土机构

- **中国信通院 CAICT** (caict.ac.cn)——**国内手机出货量官方权威数据，免费**，每月发布。国内手机大盘第一来源。
- **奥维云网 AVC** (avc-mr.com)——家电、彩电、显示，国内最权威之一（含全渠道零售）。
- **洛图科技 RUNTO** (runtotech.com)——显示、投影、智能硬件、AI/AR 眼镜、耳机等新兴消费电子，分品类细。
- **IDC China / Counterpoint 中国区**——国际机构的中国细分数据。
- **艾瑞咨询 iResearch** (iresearch.com.cn)、**易观分析 Analysys**——互联网 + 智能硬件，报告部分免费。
- **国家统计局** (stats.gov.cn)——**免费**，宏观产量、社会消费品零售总额，做大盘背景与产能用。
- **中国海关 / 商务部**——进出口贸易量（**出口型品类如便携储能、用此看出口规模**）。

---

## 3. 免费 / 半免费聚合源

- **Statista** (statista.com)——数据聚合，部分图表免费、深度付费；适合快速找单点数字，但务必回溯到它标注的原始来源再引用。
- **Our World in Data** (ourworldindata.org)——技术普及率/渗透率等宏观数据，**完全免费**。
- **199IT** (199it.com)——**免费**，搬运整合各家报告，适合扫线索，原报告还得回去找。
- **前瞻产业研究院、头豹研究院**——行业报告，部分免费。
- **公司财报与披露**——苹果、三星、小米等出货/营收一手数据，**免费且最可靠**；**财报里管理层对增长/下滑的解释，是阶段 1 归因分析的金矿**。SEC（美股）、港交所披露易（港股）、巨潮资讯（A股）。
- **行业协会**——中国电子信息产业统计、**CTA**（cta.tech，主办 CES，发布美国年度预测）、**Eurostat**（ec.europa.eu/eurostat，欧洲消费与贸易）、各国统计局（新加坡 singstat.gov.sg、日本 stat.go.jp 等）。
- **券商研究报告**——卖方深度报告归因分析常更细，可从研报平台或公开转载找线索。

---

## 4. 电商实销数据与价格追踪（看型号销量与价格走势，需工具）

公开机构数据到不了单品颗粒度；型号真实销量与价格历史靠电商工具。

**销量/类目（§2 品类×价格分布、§3 竞品销量量级）**：
- **中国**：魔镜市场情报、生意参谋（天猫商家端）、京东商智——天猫/京东类目与单品销量、价格带分布；公开看 京东/天猫 畅销榜。
- **美国/全球**：Jungle Scout、Helium 10——Amazon 类目销量与 BSR 估算；公开看 Amazon Best Sellers / Movers & Shakers、Best Buy / Newegg。
- **东南亚**：Shopee、Lazada——定价与热销品（对新马泰等市场）。
- 注意：电商工具多是**估算值**，引用标"估算"；畅销榜/搜索排名是真实需求的代理指标，不是出货量。

**价格走势/历史价（§2 价格段、§3 竞品定价、§8 定价测算）**：
- **Keepa** (keepa.com)——Amazon 全历史价格走势，支持导出。
- **CamelCamelCamel** (camelcamelcamel.com)——Amazon 价格历史，免费。
- **PriceSpy / PriceRunner**——欧洲多零售商比价。
- **Google Shopping**——快速跨平台比价。

---

## 5. 用户口碑/痛点来源（阶段 4.2 痛点挖掘 与 阶段 7 需求信号）

差评和真实吐槽不在机构报告里，去这些地方挖：

- **中国**：小红书、B站、什么值得买、知乎、电商评论区差评。
- **海外**：Amazon 评论（1–2 星）、Reddit 对应 subreddit（如 r/headphones、r/homeautomation）、YouTube 测评评论区、**Trustpilot**（品牌整体口碑）。
- 搜法：`[竞品] 1 star reviews`、`[竞品] complaints problems`、`[竞品] 翻车 缺点 吐槽`。

---

## 使用提醒（与 methodology.md 呼应）

- **口径要对齐**：出货量(台) ≠ 销量(件) ≠ 销售额(元/$)；不同机构口径不同，比较前先核对四维度（品类/指标/地域/年份）。
- **三角验证**：关键数字至少交叉 2–3 个来源，打架时给区间、说明更信哪个。
- **归因优先去财报与券商研报**：增长/衰退原因，机构新闻稿常只给数字，管理层财报解读和卖方研报才有"为什么"。
- **时效**：消费电子变化快，优先近 12–18 个月数据，旧数据标年份；检索用当前年份。
- **东南亚/新加坡市场**：偏重 Canalys(SEA)、Shopee/Lazada、当地统计局。
- **版权**：正文以转述为主，引用只给链接，不大段照抄原文。
