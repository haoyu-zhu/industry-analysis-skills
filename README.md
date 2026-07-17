# 行业分析 · Agent Skills

一套围绕**「看懂一个行业 / 品类」**的 Claude Agent Skills——从产业链利润池、竞争格局，到从市场 / 用户 / 竞品三个视角拆消费电子品类。

> 核心纪律：**证据驱动、联网检索权威源（中英双语）、每个结论挂 `[n]` 出处与置信度**。区分事实与估算，口径钉死，不拿大盘当子品类。

## 收录的 Skill

| Skill | 做什么 |
|---|---|
| [`supply-chain-analysis`](supply-chain-analysis/) | 硬件产品产业链分析：BOM 拆解 → 上游多层图谱 → 各层利润池 → 话语权 / 卡脖子 → 国产替代地图；输出 HTML 报告 + Excel（含证据库）+ 可视化（微笑曲线 / 价值量 Sankey / 供应商 2×2）。 |
| [`competitive-landscape`](competitive-landscape/) | 产业环节竞争格局与玩家图谱：市占率（含集中度）/ 技术路线之争 / 各玩家发展 / 产业时间线 / 未来趋势；输出深色仪表盘 HTML。 |
| [`consumer-electronics-market-research`](consumer-electronics-market-research/) | 消费电子市场调研与产品定义：市场规模 → 品类×价格分布 → 目标区间竞品 → 技术 → 供应链成本 →〔数据校验关卡〕→ 产品方案（TAM/SAM/SOM）。 |
| [`consumer-electronics-user-needs`](consumer-electronics-user-needs/) | 单品 / 品类的用户需求分析：场景×JTBD → 规模化用户声音 → 痛点 → 卖点对症 → 竞品输赢 → trade-off → 演化 → 趋势。 |
| [`consumer-electronics-competitive-analysis`](consumer-electronics-competitive-analysis/) | 某价位段竞品深拆：横向「一句话杀手锏」/ 纵向加价逻辑 / 可攻击空当识别，模块化可选。 |

三个消费电子 skill 互为补充：`market-research` 自上而下看大盘 → `competitive-analysis` 摊开对手 → `user-needs` 自下而上深挖单品。

## 怎么用

这些是 [Claude Agent Skills](https://docs.claude.com/en/docs/claude-code/skills)。把任意一个 skill 文件夹放到你的 skills 目录下即可（本地 Claude Code 通常是 `~/.claude/skills/`）：

```bash
cp -r supply-chain-analysis ~/.claude/skills/
```

然后在对话里说出触发词（如「分析TWS耳机的产业链」「割草机器人竞争格局」「调研阳台储能市场」），Agent 会自动挂载对应 skill。

## 相关

同系列另外两个模块：[公司分析](https://github.com/haoyu-zhu/company-analysis-skills) · [金融 / 投资](https://github.com/haoyu-zhu/finance-skills)

作者主页：<https://haoyu-zhu.github.io/me/>

## 许可

[MIT](LICENSE) © 2026 haoyu-zhu
