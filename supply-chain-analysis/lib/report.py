"""报告组装：HTML（用户房子风格）+ Excel。

HTML：证据质量头部(含英文源占比) + A–F 章节 + 徽章 + [E##]引用 + mermaid产业链图 + 数据勾稽自检表 + 参考文献。
Excel：A/C/D/E + 证据库 + 摘要 各一 sheet。
"""
from __future__ import annotations
import os
import datetime as _dt
from jinja2 import Template
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

BADGE = {"高": ('#1e8449', '高'), "中": ('#b9770e', '中'), "低": ('#922b21', '低')}


def _badge(conf: str) -> str:
    c, t = BADGE.get(conf, ('#666', conf or '—'))
    return f'<span style="background:{c};color:#fff;border-radius:3px;padding:1px 6px;font-size:11px">{t}</span>'


def _cite(eid: str) -> str:
    if not eid or eid == "E#":
        return '<sup style="color:#c0392b">[?]</sup>'
    return f'<sup><a href="#{eid}" style="color:#2980b9;text-decoration:none">[{eid}]</a></sup>'


HTML_TMPL = Template(r"""<!doctype html><html lang="zh"><head><meta charset="utf-8">
<title>{{ product }} · 产业链分析</title>
<script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
<script>mermaid.initialize({startOnLoad:true});</script>
<style>
body{font-family:"Microsoft YaHei",Arial,sans-serif;max-width:1080px;margin:24px auto;color:#222;line-height:1.6;padding:0 16px}
h1{border-bottom:3px solid #2c3e50;padding-bottom:8px}
h2{margin-top:34px;background:#2c3e50;color:#fff;padding:6px 12px;border-radius:4px}
h3{color:#2c3e50;border-left:4px solid #2c3e50;padding-left:8px}
table{border-collapse:collapse;width:100%;margin:12px 0;font-size:14px}
th,td{border:1px solid #ddd;padding:6px 9px;text-align:left;vertical-align:top}
th{background:#ecf0f1}
.c{text-align:center}
img{max-width:100%;border:1px solid #eee;border-radius:4px;margin:8px 0}
.qbar{display:flex;gap:18px;flex-wrap:wrap;background:#f8f9fa;border:1px solid #e1e4e8;border-radius:6px;padding:12px 16px;margin:10px 0}
.qbar b{font-size:20px}
.ok{color:#1e8449}.warn{color:#c0392b}
.callout{background:#f4ecf7;border-left:5px solid #8e44ad;padding:10px 14px;margin:12px 0;border-radius:4px}
.refs li{margin:3px 0;font-size:13px}
.tag{font-size:11px;border-radius:3px;padding:1px 5px;background:#eaecee}
sup a{font-size:11px}
</style></head><body>

<h1>{{ product }} · 产业链分析</h1>
<p style="color:#888">生成日期 {{ date }} · 证据驱动 · 中英双语检索（英文≥50%）</p>

<div class="qbar">
  <div><b>{{ stats.high_conf_pct }}%</b><br>拆解实测+财报实数</div>
  <div><b>{{ stats.estimate_pct }}%</b><br>LLM估算</div>
  <div><b class="{{ 'ok' if stats.english_ok else 'warn' }}">{{ stats.english_pct }}%</b><br>英文权威源占比{{ '' if stats.english_ok else '（不足50%，需补检索）' }}</div>
  <div><b>{{ stats.total }}</b><br>证据条目</div>
</div>

<h2>A. BOM 拆解</h2>
{% if bom %}
<p>合计 BOM ≈ <b>{{ bom.cost_sum }}</b>（{{ A.currency }}） · 勾稽：{{ '✅闭合' if bom.reconcile_ok else '⚠️与申报值偏差>5%' }}</p>
<table><tr><th>模块</th><th>积木</th><th class="c">成本</th><th class="c">占比</th></tr>
{% for m in bom.module_breakdown %}<tr><td>{{ m.module }}</td><td>{{ m.block_ref }}</td><td class="c">{{ m.cost }}</td><td class="c">{{ m.share_pct }}%</td></tr>{% endfor %}
</table>
<h3>物料明细</h3>
<table><tr><th>模块</th><th>物料</th><th class="c">成本</th><th>代表供应商</th><th>来源地</th><th class="c">出处</th></tr>
{% for m in A.modules %}{% for it in m['items'] %}<tr><td>{{ m.module }}</td><td>{{ it.item }}</td><td class="c">{{ it.cost }}{{ _cite(it.cost_evidence_id)|safe }}</td><td>{{ it.supplier_example }}</td><td>{{ it.origin }}</td><td class="c"></td></tr>{% endfor %}{% endfor %}
</table>
{% else %}<p>—</p>{% endif %}

<h2>B. 上游产业链图谱（结构）</h2>
<p style="color:#666">只画<b>有哪几层、每层干什么</b>；具体厂商与其特长见 E 章「产业链厂商图谱」。</p>
{% if mermaid %}<div class="mermaid">{{ mermaid }}</div>{% else %}<p>—</p>{% endif %}

<h2>C. 利润池 · 各层毛利</h2>
{% if profit_pool %}
<table><tr><th>层</th><th>代表公司</th><th class="c">毛利率</th><th class="c">单机价值量</th><th class="c">价值占比</th><th>说明</th></tr>
{% for r in profit_pool.layers %}<tr><td>{{ r.layer }}</td><td>{{ r.rep_company }}</td><td class="c">{{ r.gross_margin_pct if r.gross_margin_pct is not none else '—' }}{% if r.gross_margin_pct is not none %}%{% endif %}</td><td class="c">{{ r.value_per_unit or '—' }}</td><td class="c">{{ r.value_share_pct if r.value_share_pct is not none else '—' }}{% if r.value_share_pct is not none %}%{% endif %}</td><td></td></tr>{% endfor %}
</table>
{% if profit_pool.smile %}<p class="callout">微笑曲线：最高毛利在 <b>{{ profit_pool.smile.highest[0] }}（{{ profit_pool.smile.highest[1] }}%）</b>，最低在 <b>{{ profit_pool.smile.lowest[0] }}（{{ profit_pool.smile.lowest[1] }}%）</b>。{{ C.smile_curve_finding or '' }}</p>{% endif %}
{% if img.smile %}<img src="{{ img.smile }}">{% endif %}
{% if img.value %}<img src="{{ img.value }}">{% endif %}
{% else %}<p>—</p>{% endif %}

<h2>D. 话语权 & 卡脖子</h2>
{% if power %}
{% if power.hidden_chokepoints %}<div class="callout"><b>③ 隐形咽喉（低利润 · 高话语权，最该绑定/锁产能）：</b>{{ power.hidden_chokepoints|join('、') }}</div>{% endif %}
<table><tr><th>节点</th><th class="c">利润话语权</th><th class="c">卡脖子度</th><th class="c">综合</th><th class="c">象限</th><th>定性</th></tr>
{% for n in power.nodes %}<tr><td>{{ n.node }}</td><td class="c">{{ n['利润话语权'] }}</td><td class="c">{{ n['卡脖子度'] }}</td><td class="c"><b>{{ n['综合话语权'] }}</b></td><td class="c">{{ n['象限'] }}</td><td>{{ n.get('定性','') }}</td></tr>{% endfor %}
</table>
{% if img.quadrant %}<img src="{{ img.quadrant }}">{% endif %}
{% else %}<p>—</p>{% endif %}

<h2>E. 产业链厂商图谱 · 横向对比</h2>
<p style="color:#666">B 只画结构；这里给出每层<b>谁在做、特长是什么、行业地位</b>——给硬件 PM 做采购/供应链决策（非投资标的清单）。</p>
{% if supplier_profiles %}
{% for nd in supplier_profiles.nodes %}
<h3>{{ nd.node }} <span class="tag">{{ nd.tier }}</span> · {{ nd.role }}</h3>
<table><tr><th>厂商</th><th>主营</th><th>特长（独到之处）</th><th>行业地位</th><th>对本产品适配</th></tr>
{% for c in nd.companies %}<tr><td><b>{{ c.name }}</b><br><span style="color:#999;font-size:12px">{{ c.code }}</span></td><td>{{ c.主营 }}</td><td>{{ c.特长 }}{% if c.evidence_id %}{{ _cite(c.evidence_id)|safe }}{% endif %}</td><td><span class="tag">{{ c.地位 }}</span></td><td>{{ c.适配 }}</td></tr>{% endfor %}
</table>
{% endfor %}
{% endif %}
{% if img.matrix or compare %}<h3>品牌 → 供应商矩阵（同品类多厂商）</h3>{% endif %}
{% if img.matrix %}<img src="{{ img.matrix }}">{% endif %}
{% if compare %}
<table><tr><th>品牌</th><th class="c">自研率（按BOM成本）</th></tr>
{% for b,v in compare.self_research_rate.items() %}<tr><td>{{ b }}</td><td class="c">{{ v if v is not none else '—' }}{% if v is not none %}%{% endif %}</td></tr>{% endfor %}
</table>
{% if compare.common_suppliers %}<p><b>行业公共供应商（多数品牌共用 → 系统性话语权）：</b>{% for s in compare.common_suppliers %}{{ s.supplier }}（{{ s.used_by|join('/') }}）{% if not loop.last %}；{% endif %}{% endfor %}</p>{% endif %}
{% endif %}
{% if E and E.margin_diff_explained %}<p class="callout">{{ E.margin_diff_explained }}</p>{% endif %}

<h2>F. 风险 · 国产替代 · 采购策略</h2>
{% if F %}
<h3>风险</h3><table><tr><th>节点</th><th>类型</th><th class="c">暴露</th><th>说明</th></tr>
{% for r in F.risks %}<tr><td>{{ r.node }}</td><td>{{ r.risk_type }}</td><td class="c">{{ r.exposure }}</td><td>{{ r.desc }}{{ _cite(r.evidence_id)|safe }}</td></tr>{% endfor %}</table>
<h3>国产替代地图</h3><table><tr><th>节点</th><th class="c">国产化率</th><th>国产二供</th><th>成熟度</th></tr>
{% for r in F.localization_map %}<tr><td>{{ r.node }}</td><td class="c">{{ r.localization_pct }}%</td><td>{{ r.domestic_alt|join('、') }}</td><td>{{ r.maturity }}</td></tr>{% endfor %}</table>
<h3>采购打法</h3><table><tr><th>节点</th><th class="c">象限</th><th>建议</th></tr>
{% for r in F.procurement_strategy %}<tr><td>{{ r.node }}</td><td class="c">{{ r['象限'] }}</td><td>{{ r.play }}</td></tr>{% endfor %}</table>
{% else %}<p>—</p>{% endif %}

<h2>附录 · 数据勾稽自检</h2>
<table><tr><th>校验项</th><th>结果</th></tr>
{% for chk in checks %}<tr><td>{{ chk[0] }}</td><td>{{ chk[1] }}</td></tr>{% endfor %}
</table>

<h2 id="refs">参考文献 / 证据库</h2>
<ol class="refs">
{% for c in citations %}<li id="{{ c.id }}">[{{ c.id }}] <span class="tag">{{ c.source_type }}</span> <span class="tag">{{ c.lang or '?' }}</span> {{ c.text }} · 置信{{ c.confidence }}</li>{% endfor %}
</ol>
</body></html>""")


def build_html(product, instance, computed, ledger, viz, outpath):
    stats = ledger.stats()
    bom = computed.get("bom")
    checks = [
        ("BOM 各模块成本之和 ≟ 申报合计", "✅闭合" if (bom and bom["reconcile_ok"]) else "⚠️/无申报值"),
        ("BOM 占比合计 ≟ 100%", f"{bom['share_sum']}%" if bom else "—"),
        ("英文权威源占比 ≥ 50%", ("✅ %.0f%%" % stats["english_pct"]) if stats["english_ok"] else ("⚠️ %.0f%%" % stats["english_pct"])),
        ("引用断链（被引但无证据）", "✅无" if not ledger.check_refs(_refs(instance)) else ("⚠️" + "、".join(ledger.check_refs(_refs(instance))))),
    ]
    html = HTML_TMPL.render(
        product=product, date=_dt.date.today().isoformat(), stats=stats,
        A=instance.get("A_bom", {}), bom=bom,
        mermaid=viz.get("mermaid"),
        C=instance.get("C_profit_pool", {}), profit_pool=computed.get("profit_pool"),
        power=computed.get("power"),
        E=instance.get("E_compare", {}), compare=computed.get("compare"),
        supplier_profiles=instance.get("supplier_profiles"),
        F=instance.get("F_risk", {}),
        img={k: (os.path.basename(v) if v else None) for k, v in viz.items() if k != "mermaid"},
        checks=checks, citations=ledger.citations(), _cite=_cite,
    )
    with open(outpath, "w", encoding="utf-8") as f:
        f.write(html)
    return outpath


def _refs(instance):
    from evidence import collect_referenced_ids
    return collect_referenced_ids(instance)


def build_excel(product, instance, computed, ledger, outpath):
    wb = openpyxl.Workbook()
    hdr = Font(bold=True, color="FFFFFF"); fill = PatternFill("solid", fgColor="2C3E50")

    def sheet(name, rows):
        ws = wb.create_sheet(name)
        for j, h in enumerate(rows[0], 1):
            cell = ws.cell(1, j, h); cell.font = hdr; cell.fill = fill
        for i, r in enumerate(rows[1:], 2):
            for j, v in enumerate(r, 1):
                ws.cell(i, j, v)
        for col in ws.columns:
            w = max((len(str(c.value)) for c in col if c.value is not None), default=8)
            ws.column_dimensions[col[0].column_letter].width = min(40, w + 2)
        return ws

    wb.remove(wb.active)
    # 摘要
    st = ledger.stats()
    sheet("摘要", [["指标", "值"],
                  ["产品", product],
                  ["拆解实测+财报实数占比", f"{st['high_conf_pct']}%"],
                  ["LLM估算占比", f"{st['estimate_pct']}%"],
                  ["英文源占比", f"{st['english_pct']}%（{'达标' if st['english_ok'] else '不足'}）"],
                  ["证据条目数", st["total"]]])
    # A
    if computed.get("bom"):
        rows = [["模块", "积木", "成本", "占比%"]]
        for m in computed["bom"]["module_breakdown"]:
            rows.append([m["module"], m["block_ref"], m["cost"], m["share_pct"]])
        sheet("A_BOM", rows)
    # C
    if computed.get("profit_pool"):
        rows = [["层", "代表公司", "毛利率%", "单机价值量", "价值占比%"]]
        for r in computed["profit_pool"]["layers"]:
            rows.append([r["layer"], r["rep_company"], r["gross_margin_pct"], r["value_per_unit"], r["value_share_pct"]])
        sheet("C_利润池", rows)
    # D
    if computed.get("power"):
        rows = [["节点", "利润话语权", "卡脖子度", "综合", "象限"]]
        for n in computed["power"]["nodes"]:
            rows.append([n["node"], n["利润话语权"], n["卡脖子度"], n["综合话语权"], n["象限"]])
        sheet("D_话语权", rows)
    # E1 厂商能力图谱
    sp = instance.get("supplier_profiles")
    if sp and sp.get("nodes"):
        rows = [["节点", "层", "厂商", "代码", "主营", "特长", "行业地位", "对本产品适配"]]
        for nd in sp["nodes"]:
            for c in nd.get("companies", []):
                rows.append([nd.get("node"), nd.get("tier"), c.get("name"), c.get("code"),
                             c.get("主营"), c.get("特长"), c.get("地位"), c.get("适配")])
        sheet("E1_厂商图谱", rows)
    # E2 品牌横向对比
    if computed.get("compare"):
        rows = [["品牌", "自研率%"]]
        for b, v in computed["compare"]["self_research_rate"].items():
            rows.append([b, v])
        sheet("E2_对比", rows)
    # 证据库
    erows = [["id", "claim", "value", "unit", "source_type", "source_ref", "lang", "as_of", "confidence", "scope", "note"]]
    for e in ledger.to_rows():
        erows.append([e.get(k) for k in ["id", "claim", "value", "unit", "source_type", "source_ref", "lang", "as_of", "confidence", "scope", "note"]])
    sheet("证据库", erows)

    wb.save(outpath)
    return outpath
