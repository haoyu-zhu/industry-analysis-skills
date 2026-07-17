# 交付物规格 (deliverables.md)

## 品类×价格分布图

这是本调研的标志性图表。目标：一眼看清**哪些"品类×价格"格子拥挤（红海）、哪些空白（机会）**。

**推荐图型：气泡矩阵 (bubble matrix)**
- X 轴：价格段（入门 / 中端 / 高端 / 旗舰，标当地货币区间）。
- Y 轴：主流品类/形态（用阶段 2 确定的分类）。
- 气泡大小：该格子的相对热度（在售 SKU 数 / 销量级别 / 代表品牌数，三选一，图注说明用的哪个）。
- 气泡颜色：可选——用颜色区分中国 vs 海外，或标情绪/增长。
- **空白格子**：用浅色虚线框或文字标"机会区"，明确指出。

数据不足时用量级气泡（大/中/小三档）并在图注写明是估算。

**生成方式**：matplotlib。中文标签需设中文字体避免乱码。示例骨架：

```python
import matplotlib.pyplot as plt
import matplotlib
# 中文字体（容器内若有思源/Noto 字体则指定，否则退化英文标签）
matplotlib.rcParams['axes.unicode_minus'] = False

categories = ['入耳式', '头戴式', '开放式', '骨传导']      # Y 轴：阶段2确定
price_bands = ['<¥200', '¥200-500', '¥500-1000', '>¥1000'] # X 轴
# heat[i][j] = 类别 i 在价格段 j 的相对热度
heat = [[...], ...]

fig, ax = plt.subplots(figsize=(10, 6))
for i, cat in enumerate(categories):
    for j, _ in enumerate(price_bands):
        size = heat[i][j]
        if size > 0:
            ax.scatter(j, i, s=size*40, alpha=0.6)
        else:  # 标机会区
            ax.scatter(j, i, s=200, facecolors='none', edgecolors='gray', linestyles='--')
ax.set_xticks(range(len(price_bands))); ax.set_xticklabels(price_bands)
ax.set_yticks(range(len(categories))); ax.set_yticklabels(categories)
ax.set_xlabel('价格段'); ax.set_ylabel('品类/形态')
ax.set_title('品类×价格分布（气泡=相对热度，虚线框=机会区）')
plt.tight_layout()
plt.savefig('/mnt/user-data/outputs/category_price_distribution.png', dpi=150)
```

若中文乱码：先 `fc-list :lang=zh` 查可用中文字体并设到 `font.sans-serif`；查不到就用英文标签 + 报告正文中文解读。

也可用热力图 (heatmap) 替代气泡矩阵，看哪种更能体现该品类的数据。

## 产品定位散点图（必出，与气泡矩阵互补）

气泡矩阵看的是"供给密度"，散点图看的是"每个真实产品落在哪"——两张都要出。

- **X 轴**：品类（离散，用阶段 2 确定的分类）。
- **Y 轴**：价格（连续，当地货币）。
- **每个点**：一个具体型号，点上标 **品牌+型号**。
- **机会区**：把空白价格×品类区间用浅色矩形高亮 + 文字标注。
- **价格段参考线**：在 Y 轴画入门/主流/高端的水平虚线，帮助读图。

**防标签重叠是硬要求**（用户明确要求"不要挤在一块"）：
1. 用 `adjustText` 库自动排布标签：`pip install adjustText --break-system-packages`，`from adjustText import adjust_text`。
2. 同价位/同品类的点做轻微水平抖动（`x = 类别序号 + 随机±0.18`），避免竖直叠死。
3. `adjust_text(texts, ax=ax, expand=(1.35,1.9), force_text=(0.5,0.9), arrowprops=dict(arrowstyle='-', color='#bbb', lw=0.6))`——加引线连回原点。
4. 同类同价的型号，可把价格各错开几十元（标注为估算）以助分离。

产品数量多时（>25），可只标代表性型号，其余以无标签点呈现，或拆成两张（中低端/高端）。保存为 `/mnt/user-data/outputs/product_positioning_scatter.png`。

## HTML 报告（最终交付格式）

研究报告的最终交付格式是**自包含的单个 `.html` 文件**（`market_research_report.html`），用户双击即可在浏览器看，排版稳定、表格清晰、图能直接显示。要求：

- **自包含**：CSS 内联在 `<head>` 的 `<style>` 里，不引外部 CSS/JS/CDN，离线可看。
- **两张分布图嵌入**：用 `<img>` 引入 `category_price_distribution.png` 与 `product_positioning_scatter.png`。优先**同目录相对路径**（`<img src="category_price_distribution.png">`，三个文件放一起）；若要做到真正单文件可迁移，则把 PNG 读成 base64 内联（`<img src="data:image/png;base64,...">`）。每张图配 `<figcaption>` 写图注与解读。
- **所有数据用 `<table>`**：规模表、竞品对比、BOM/单位经济、份额表、以及附录 A 的数据勾稽自检表，全部用 HTML 表格，不要把数字塞进段落。给表格加斑马纹/表头底色，估算值的单元格加浅色背景或 `(估算)` 角标。
- **引用与参考文献**：正文的 `[n]` 用上标 `<sup>` 或 `<a href="#ref-n">[n]</a>` 锚点跳到文末参考文献列表；参考文献区每条 URL 用真实可点击 `<a href>`。
- **置信度**：高/中/低用小色块标签（如绿/黄/红的 `<span>` badge）直观呈现。
- **可读性**：限定正文宽度（如 `max-width:900px; margin:auto`）、合适行高、中文无衬线字体栈（`-apple-system, "Microsoft YaHei", "PingFang SC", sans-serif`）、章节用 `<h2>` 配分隔线。阶段 6.5 关卡那条分隔线可用醒目的 `<hr>` + 提示框。

样式骨架（按需扩展，别照搬死）：

```html
<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>[品类] 市场调研与产品方案</title>
<style>
  body{font-family:-apple-system,"Microsoft YaHei","PingFang SC",sans-serif;
       max-width:900px;margin:2rem auto;padding:0 1rem;line-height:1.7;color:#222}
  h1{font-size:1.8rem} h2{border-bottom:2px solid #e0e0e0;padding-bottom:.3rem;margin-top:2.4rem}
  table{border-collapse:collapse;width:100%;margin:1rem 0;font-size:.92rem}
  th,td{border:1px solid #ddd;padding:.5rem .6rem;text-align:left}
  th{background:#f5f7fa} tr:nth-child(even){background:#fafbfc}
  td.est{background:#fff8e6}            /* 估算值底色 */
  figure{margin:1.2rem 0;text-align:center} img{max-width:100%;height:auto}
  figcaption{font-size:.85rem;color:#666;margin-top:.4rem}
  sup a{color:#1769aa;text-decoration:none}
  .conf-high{color:#1a7f37} .conf-mid{color:#b58100} .conf-low{color:#c0392b}
  .badge{display:inline-block;padding:.05rem .4rem;border-radius:.5rem;font-size:.75rem}
  .gate{background:#fff3cd;border:1px solid #ffe69c;padding:.8rem 1rem;border-radius:.5rem;margin:1.6rem 0}
</style></head><body>
  <h1>[品类] 市场调研与产品方案</h1>
  <!-- 0~7 节：标题 <h2>/<h3> + 表格 + 两张 <figure><img> -->
  <div class="gate">数据校验关卡：以上为市场数据，请确认/修正后再生成第 8 节产品方案。</div>
  <!-- 8 节 + 附录 A 数据勾稽自检表 + 参考文献 -->
</body></html>
```

> 注：写 HTML 不必读 docx/pptx 的 SKILL.md——直接写文件即可。用户另外要 Word/PPT 时才去读对应 skill。

## xlsx 数据表格

做 xlsx 前先读 `/mnt/skills/public/xlsx/SKILL.md`。建议至少三个 sheet：
1. **品类×价格矩阵**：分布图背后的原始数据（行=品类，列=价格段，值=热度/SKU 数），附数据来源列。
2. **竞品对比**：竞品 × (价格 / 关键功能 / 卖点 / 渠道 / 评分 / 上市时间)。
3. **BOM 与单位经济**：BOM 明细表 + 单位经济测算（含目标毛利率）。

数字单元格标清单位与货币；估算值单独标色或加备注。

## 数据勾稽自检表（附录 A，HTML 报告内必放一张）

输出前对核心口径做交叉校验，并在报告附录 A 用一张表公示结果，让读者一眼看出数据自洽。每行一项校验，列出双方数字、推算值、结论：

| 校验项 | 口径(品类/地域/年份) | A 值 | B 值 | A×B 或 A÷B 推算 | 报告中对应数 | 结论 |
|---|---|---|---|---|---|---|
| 出货量 × 单价 ≟ 销售额 | 开放式耳机/中国/2024 | 出货 2492 万台 | 均价 ¥210/台 | ≈¥52.3 亿 | 销售额 ¥55 亿[n] | 对得上(差 5%) |
| 份额 × 大盘 ≟ 玩家销售额 | TWS/全球/2024 | 龙头份额 25% | 大盘 $X 亿 | ≈$Y 亿 | 该品牌营收 $Z 亿[n] | … |
| 各玩家份额合计 ≟ 100% | …销售额份额 | Top5 合计 78% | 其他 22% | =100% | — | 闭合 |
| 自下而上 SOM ≟ 自上而下大盘量级 | …/中国/2026 | 人群×渗透×单价 | — | ≈¥W 亿 | 第1节大盘 ¥V 亿 | 同量级 |

校验规则：① **出货量×单价≈销售额**，三者给两个反推第三个，偏差>±15% 要追因（单价取价口径不一致 / 出货混了销量 / 抄错）。② **份额×对应口径大盘≈该玩家销售额**，且份额必须用同口径大盘核（销量份额配销量大盘、销售额份额配销售额大盘，不可交叉）。③ **份额合计≈100%**，缺口要用"其他"补齐交代。④ **TAM/SAM/SOM 与阶段 1 大盘量级一致**，差一个数量级就回查假设。对不齐的项，结论列写"有偏差(原因)"或"未找到/未公示"，绝不硬凑。

## 文件落位

三个文件存到 `/mnt/user-data/outputs/`：`market_research_report.html`、`category_price_distribution.png`、`product_positioning_scatter.png`，外加 xlsx。HTML 用同目录相对路径（或 base64）嵌入两张 PNG。最后 present_files 一并呈现，**HTML 报告排第一**。
