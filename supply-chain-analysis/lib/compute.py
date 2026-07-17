"""所有确定性计算：BOM 占比、利润池/价值捕获、话语权指数、HHI、自研率、数据勾稽。

输入 = A–F 实例(dict)，输出 = 计算结果(dict)，不改原实例（除非显式回填占比）。
打分/抽数不在这里——只做算术。
"""
from __future__ import annotations

# 话语权 rubric 权重（与 reference/power_rubric.md 一致）
PROFIT_WEIGHTS = {"D1_集中度": 0.30, "D2_技术壁垒": 0.35, "D3_毛利": 0.35}
CHOKE_WEIGHTS = {"D1_集中度": 0.20, "D4_可替代性": 0.30, "D5_产能弹性": 0.20, "D6_地缘暴露": 0.30}
QUAD_THRESHOLD = 50.0  # 0–100 指数的高/低分界；毛利用 D3 score>=3 视为高


# ---------- A 类：BOM ----------
def compute_bom(A: dict) -> dict:
    """回填 bom_share_pct（按 cost），返回合计与勾稽结果。"""
    items = []
    for m in A.get("modules", []):
        for it in m.get("items", []):
            items.append((m["module"], it))
    total = sum((it.get("cost") or 0) for _, it in items)
    declared = (A.get("bom_total") or {}).get("value") or 0
    for _, it in items:
        if total > 0:
            it["bom_share_pct"] = round(100 * (it.get("cost") or 0) / total, 1)
    share_sum = round(sum(it.get("bom_share_pct") or 0 for _, it in items), 1)
    return {
        "item_count": len(items),
        "cost_sum": round(total, 2),
        "declared_total": declared,
        "share_sum": share_sum,
        "reconcile_ok": (declared == 0) or abs(total - declared) / max(declared, 1e-9) <= 0.05,
        "module_breakdown": _module_breakdown(A, total),
    }


def _module_breakdown(A: dict, total: float) -> list[dict]:
    out = []
    for m in A.get("modules", []):
        c = sum((it.get("cost") or 0) for it in m.get("items", []))
        out.append({"module": m["module"], "block_ref": m.get("block_ref", ""),
                    "cost": round(c, 2), "share_pct": round(100 * c / total, 1) if total else 0})
    return sorted(out, key=lambda x: -x["share_pct"])


# ---------- C 类：利润池 ----------
def compute_profit_pool(C: dict) -> dict:
    layers = C.get("layers", [])
    rows = []
    for L in layers:
        gm = L.get("gross_margin_pct")
        vpu = L.get("value_per_unit") or 0
        rows.append({
            "layer": L.get("layer"),
            "rep_company": L.get("rep_company", ""),
            "gross_margin_pct": gm,
            "value_per_unit": vpu,
            "gross_profit_per_unit": round(vpu * gm / 100, 3) if (gm is not None and vpu) else None,
        })
    total_value = sum(r["value_per_unit"] for r in rows) or 0
    for r in rows:
        r["value_share_pct"] = round(100 * r["value_per_unit"] / total_value, 1) if total_value else None
    margins = [(r["layer"], r["gross_margin_pct"]) for r in rows if r["gross_margin_pct"] is not None]
    smile = None
    if margins:
        hi = max(margins, key=lambda x: x[1])
        lo = min(margins, key=lambda x: x[1])
        smile = {"highest": hi, "lowest": lo}
    return {"layers": rows, "total_value_per_unit": round(total_value, 2), "smile": smile}


# ---------- D 类：话语权 ----------
def _norm(weighted_sum: float, weights: dict) -> float:
    """加权(1–5)→0–100。"""
    max_w = sum(weights.values()) * 5
    min_w = sum(weights.values()) * 1
    return round(100 * (weighted_sum - min_w) / (max_w - min_w), 1)


def compute_power_node(node: dict) -> dict:
    s = {k: (v.get("score") if isinstance(v, dict) else v) for k, v in node.get("scores", {}).items()}
    prof_raw = sum(s.get(k, 1) * w for k, w in PROFIT_WEIGHTS.items())
    choke_raw = sum(s.get(k, 1) * w for k, w in CHOKE_WEIGHTS.items())
    profit_power = _norm(prof_raw, PROFIT_WEIGHTS)
    choke = _norm(choke_raw, CHOKE_WEIGHTS)
    overall = max(profit_power, choke)
    margin_high = (s.get("D3_毛利", 1) >= 3)
    power_high = overall >= QUAD_THRESHOLD
    quad = {
        (True, True): "①真·命门",
        (True, False): "②肥但脆",
        (False, True): "③隐形咽喉",
        (False, False): "④红海耗材",
    }[(margin_high, power_high)]
    node["利润话语权"] = profit_power
    node["卡脖子度"] = choke
    node["综合话语权"] = overall
    node["象限"] = quad
    return node


def compute_power(D: dict) -> dict:
    nodes = [compute_power_node(n) for n in D.get("nodes", [])]
    buckets = {"①真·命门": [], "②肥但脆": [], "③隐形咽喉": [], "④红海耗材": []}
    for n in nodes:
        buckets[n["象限"]].append(n["node"])
    return {"nodes": nodes, "quadrants": buckets,
            "hidden_chokepoints": buckets["③隐形咽喉"]}


# ---------- E 类：横向对比 ----------
def hhi(shares: list[float]) -> float:
    """赫芬达尔指数（份额为 0–100 的百分数）。"""
    return round(sum((s) ** 2 for s in shares), 1)


def compute_compare(E: dict, A: dict | None = None) -> dict:
    """自研率 = 自研模块的 BOM 成本占比（需 A 提供模块成本）。"""
    module_cost = {}
    if A:
        for mb in _module_breakdown(A, sum((it.get("cost") or 0)
                                           for m in A.get("modules", []) for it in m.get("items", []))):
            module_cost[mb["module"]] = mb["cost"]
            module_cost[mb["block_ref"]] = mb["cost"]
    brands = E.get("brands", [])
    rate = {b: {"self_cost": 0.0, "known_cost": 0.0} for b in brands}
    for row in E.get("matrix", []):
        key = row.get("block_ref") or row.get("module")
        cost = module_cost.get(key) or module_cost.get(row.get("module")) or 0
        for b in brands:
            cell = row.get("by_brand", {}).get(b, {})
            sm = cell.get("self_made")
            rate[b]["known_cost"] += cost
            if sm is True or sm == "部分":
                rate[b]["self_cost"] += cost * (1.0 if sm is True else 0.5)
    self_rate = {b: (round(100 * rate[b]["self_cost"] / rate[b]["known_cost"], 1)
                     if rate[b]["known_cost"] else None) for b in brands}
    # 行业公共供应商：被≥半数品牌共用
    supplier_use: dict[str, set] = {}
    for row in E.get("matrix", []):
        for b, cell in row.get("by_brand", {}).items():
            sup = (cell.get("supplier") or "").strip()
            if sup and not cell.get("self_made"):
                for one in [x.strip() for x in sup.replace("、", "/").split("/") if x.strip()]:
                    supplier_use.setdefault(one, set()).add(b)
    common = [{"supplier": k, "used_by": sorted(v), "n": len(v)}
              for k, v in supplier_use.items() if len(v) >= max(2, (len(brands) + 1) // 2)]
    common.sort(key=lambda x: -x["n"])
    return {"self_research_rate": self_rate, "common_suppliers": common}


def run_all(instance: dict) -> dict:
    out = {}
    if "A_bom" in instance:
        out["bom"] = compute_bom(instance["A_bom"])
    if "C_profit_pool" in instance:
        out["profit_pool"] = compute_profit_pool(instance["C_profit_pool"])
    if "D_power" in instance:
        out["power"] = compute_power(instance["D_power"])
    if "E_compare" in instance:
        out["compare"] = compute_compare(instance["E_compare"], instance.get("A_bom"))
    return out


if __name__ == "__main__":  # 自测
    node = {"node": "成熟制程/IP", "scores": {"D1_集中度": {"score": 4}, "D2_技术壁垒": {"score": 4},
            "D3_毛利": {"score": 2}, "D4_可替代性": {"score": 4}, "D5_产能弹性": {"score": 3},
            "D6_地缘暴露": {"score": 4}}}
    r = compute_power_node(dict(node))
    print(r["利润话语权"], r["卡脖子度"], r["综合话语权"], r["象限"])
    assert r["象限"] == "③隐形咽喉", r["象限"]
    print("compute.py self-test OK")
