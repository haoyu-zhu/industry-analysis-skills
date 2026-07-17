"""驱动：实例 JSON → 计算 → 出图 → HTML + Excel。

用法：python run.py <instance.json> <outdir> [产品名]
实例 JSON 形如 {product, A_bom, B_chain, C_profit_pool, D_power, E_compare, F_risk, evidence:[...]}。
A–F 由调用方 LLM 按 schema/ 填好（数字均挂 evidence_id，证据由 WebSearch 取得后写进 evidence[]）。
"""
import sys, os, json
try:
    sys.stdout.reconfigure(encoding="utf-8")   # Windows 控制台默认 gbk，避免 emoji/中文崩溃
except Exception:
    pass
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "lib"))

import compute, visualize, report          # noqa: E402
from evidence import EvidenceLedger, collect_referenced_ids  # noqa: E402


def main(instance_path, outdir, product=None):
    with open(instance_path, encoding="utf-8") as f:
        instance = json.load(f)
    product = product or instance.get("product", "产品")
    os.makedirs(outdir, exist_ok=True)

    ledger = EvidenceLedger.from_list(instance.get("evidence", []))

    # 校验：引用断链
    missing = ledger.check_refs(collect_referenced_ids(instance))
    if missing:
        print(f"⚠️ 引用断链（被引但无证据）: {missing}")

    computed = compute.run_all(instance)
    viz = visualize.render_all(computed, instance, outdir)

    html = report.build_html(product, instance, computed, ledger, viz,
                             os.path.join(outdir, f"{product}_产业链分析.html"))
    xlsx = report.build_excel(product, instance, computed, ledger,
                              os.path.join(outdir, f"{product}_产业链数据.xlsx"))

    st = ledger.stats()
    print(f"✅ {product}")
    print(f"   HTML : {html}")
    print(f"   Excel: {xlsx}")
    print(f"   图   : {[k for k,v in viz.items() if v and k!='mermaid']}")
    print(f"   证据 : {st['total']} 条 · 高可信 {st['high_conf_pct']}% · 英文源 {st['english_pct']}% "
          f"({'达标' if st['english_ok'] else '不足50%'})")
    if computed.get("power", {}).get("hidden_chokepoints"):
        print(f"   隐形咽喉: {computed['power']['hidden_chokepoints']}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
