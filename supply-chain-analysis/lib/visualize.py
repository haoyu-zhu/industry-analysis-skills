"""可视化：利润池微笑曲线 / 话语权 2×2 / 价值量分布 / 供应商矩阵 / 产业链图谱(mermaid)。

产出 PNG（matplotlib, Agg）+ mermaid 文本（嵌 HTML）。中文字体走 Microsoft YaHei。
所有函数对缺数据健壮：数据不足则跳过并返回 None。
"""
from __future__ import annotations
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

QUAD_COLOR = {"①真·命门": "#c0392b", "②肥但脆": "#e67e22",
              "③隐形咽喉": "#8e44ad", "④红海耗材": "#7f8c8d"}


def smile_curve(profit_pool: dict, outpath: str) -> str | None:
    rows = [r for r in profit_pool.get("layers", []) if r.get("gross_margin_pct") is not None]
    if len(rows) < 2:
        return None
    names = [r["layer"] for r in rows]
    gm = [r["gross_margin_pct"] for r in rows]
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(range(len(rows)), gm, "-o", color="#2c3e50", lw=2)
    for i, v in enumerate(gm):
        ax.annotate(f"{v:.0f}%", (i, v), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=9)
    ax.set_xticks(range(len(rows)))
    ax.set_xticklabels(names, rotation=20, ha="right", fontsize=9)
    ax.set_ylabel("毛利率 %")
    ax.set_title("利润池 · 微笑曲线（上游 → 下游）")
    ax.grid(axis="y", ls="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(outpath, dpi=130)
    plt.close(fig)
    return outpath


def power_quadrant(power: dict, outpath: str) -> str | None:
    nodes = power.get("nodes", [])
    if not nodes:
        return None
    fig, ax = plt.subplots(figsize=(8, 7))
    ax.axvline(50, color="#bbb", lw=1)
    ax.axhline(50, color="#bbb", lw=1)
    # 防标签重叠：对坐标接近的点，标签轮换不同方向偏移
    placed: list[tuple[float, float]] = []
    offsets = [(8, 6), (8, -12), (-8, 14), (-8, -16), (8, 20), (-8, -28)]
    for n in nodes:
        x = min(n.get("综合话语权", 0), 97)   # 贴边的点稍微内收，留出标签空间
        d3 = (n.get("scores", {}).get("D3_毛利", {}) or {})
        d3s = d3.get("score") if isinstance(d3, dict) else d3
        y = (d3s or 1) * 20 - 10  # 1–5 → 10..90
        c = QUAD_COLOR.get(n.get("象限"), "#333")
        ax.scatter(x, y, s=120, color=c, edgecolors="k", zorder=3)
        k = sum(1 for px, py in placed if abs(px - x) < 12 and abs(py - y) < 12)
        dx, dy = offsets[k % len(offsets)]
        ha = "left" if dx > 0 else "right"
        ax.annotate(n["node"], (x, y), textcoords="offset points", xytext=(dx, dy),
                    fontsize=8, ha=ha,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.75))
        placed.append((x, y))
    ax.set_xlim(0, 100); ax.set_ylim(0, 100)
    ax.set_xlabel("话语权（综合：利润话语权 / 卡脖子度 取大）→")
    ax.set_ylabel("毛利水平（D3）→")
    ax.set_title("话语权 × 利润 2×2  （③左上=隐形咽喉★）")
    ax.text(2, 95, "②肥但脆", color=QUAD_COLOR["②肥但脆"], fontsize=11, va="top")
    ax.text(74, 95, "①真·命门", color=QUAD_COLOR["①真·命门"], fontsize=11, va="top")
    ax.text(2, 5, "④红海耗材", color=QUAD_COLOR["④红海耗材"], fontsize=11)
    ax.text(70, 5, "③隐形咽喉★", color=QUAD_COLOR["③隐形咽喉"], fontsize=11)
    fig.tight_layout()
    fig.savefig(outpath, dpi=130)
    plt.close(fig)
    return outpath


def value_distribution(profit_pool: dict, outpath: str) -> str | None:
    rows = [r for r in profit_pool.get("layers", []) if (r.get("value_per_unit") or 0) > 0]
    if not rows:
        return None
    names = [r["layer"] for r in rows]
    vals = [r["value_per_unit"] for r in rows]
    fig, ax = plt.subplots(figsize=(10, 4.2))
    bars = ax.barh(range(len(rows)), vals, color="#16a085")
    ax.set_yticks(range(len(rows))); ax.set_yticklabels(names, fontsize=9)
    ax.invert_yaxis()
    for i, (b, r) in enumerate(zip(bars, rows)):
        share = r.get("value_share_pct")
        lab = f"{vals[i]:.1f}" + (f"  ({share:.0f}%)" if share is not None else "")
        ax.text(b.get_width(), i, "  " + lab, va="center", fontsize=8)
    ax.set_xlabel("单机价值量")
    ax.set_title("各层单机价值量分布（谁拿走了价值）")
    fig.tight_layout()
    fig.savefig(outpath, dpi=130)
    plt.close(fig)
    return outpath


def supplier_matrix(E: dict, outpath: str) -> str | None:
    rows = E.get("matrix", [])
    brands = E.get("brands", [])
    if not rows or not brands:
        return None
    fig, ax = plt.subplots(figsize=(2 + 2.2 * len(brands), 1 + 0.7 * len(rows)))
    ax.set_xlim(0, len(brands)); ax.set_ylim(0, len(rows))
    ax.axis("off")
    for j, b in enumerate(brands):
        ax.text(j + 0.5, len(rows) + 0.3, b, ha="center", fontweight="bold", fontsize=10)
    for i, row in enumerate(rows):
        y = len(rows) - 1 - i
        ax.text(-0.1, y + 0.5, row.get("module", ""), ha="right", va="center", fontsize=9, fontweight="bold")
        for j, b in enumerate(brands):
            cell = row.get("by_brand", {}).get(b, {})
            sup = cell.get("supplier", "") or "—"
            sm = cell.get("self_made")
            color = "#d5f5e3" if sm is True else ("#fdebd0" if sm == "部分" else "#f2f3f4")
            ax.add_patch(plt.Rectangle((j, y), 1, 1, facecolor=color, edgecolor="#ccc"))
            tag = "[自研]" if sm is True else ("[半自研]" if sm == "部分" else "")
            ax.text(j + 0.5, y + 0.5, sup + ("\n" + tag if tag else ""), ha="center", va="center", fontsize=8)
    ax.set_title("供应商矩阵（绿=自研 / 橙=部分自研）", fontsize=11)
    fig.tight_layout()
    fig.savefig(outpath, dpi=130)
    plt.close(fig)
    return outpath


def chain_mermaid(B: dict) -> str:
    """产业链图谱 → mermaid flowchart 文本（HTML 里用 mermaid.js 渲染）。

    只画【层级结构 + 每层角色】，不渲染公司名——公司放到厂商能力图谱（横向对比阶段）。
    """
    lines = ["flowchart LR"]
    for ci, chain in enumerate(B.get("chains", [])):
        comp = chain.get("component", f"件{ci}")
        tiers = chain.get("tiers", [])
        prev = None
        for ti, t in enumerate(tiers):
            nid = f"c{ci}t{ti}"
            desc = t.get("desc", "")
            label = f'{t.get("tier","")}·{t.get("role","")}' + (f'<br/><small>{desc}</small>' if desc else "")
            lines.append(f'  {nid}["{label}"]')
            if prev:
                lines.append(f"  {prev} --> {nid}")
            else:
                lines.append(f'  C{ci}(("{comp}")) --> {nid}')
            prev = nid
    return "\n".join(lines)


def render_all(computed: dict, instance: dict, outdir: str) -> dict:
    os.makedirs(outdir, exist_ok=True)
    res = {}
    if "profit_pool" in computed:
        res["smile"] = smile_curve(computed["profit_pool"], os.path.join(outdir, "smile_curve.png"))
        res["value"] = value_distribution(computed["profit_pool"], os.path.join(outdir, "value_distribution.png"))
    if "power" in computed:
        res["quadrant"] = power_quadrant(computed["power"], os.path.join(outdir, "power_quadrant.png"))
    if "E_compare" in instance:
        res["matrix"] = supplier_matrix(instance["E_compare"], os.path.join(outdir, "supplier_matrix.png"))
    if "B_chain" in instance:
        res["mermaid"] = chain_mermaid(instance["B_chain"])
    return res
