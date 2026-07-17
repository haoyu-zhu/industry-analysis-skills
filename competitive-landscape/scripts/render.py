#!/usr/bin/env python3
"""Render a competitive-landscape landscape.json into a dark dashboard HTML.

Usage:  python scripts/render.py <landscape.json> [output.html]

Code is dumb on purpose: it only validates lightly and visualizes the JSON the
LLM filled. All research and judgment live in SKILL.md. Missing optional fields
degrade gracefully; validation problems print as warnings, never crash.
"""
import sys, json, html, io

try:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
except Exception:
    pass

MOMENTUM = {"rising": ("↗ rising", "up"), "holding": ("→ holding", "flat"),
            "declining": ("↘ declining", "down")}
TIER_LBL = {"leader": "领跑", "challenger": "挑战者", "niche": "利基", "entrant": "新进入"}
MATURITY = {"mainstream": "主流", "emerging": "新兴", "legacy": "退潮"}


def esc(x):
    return html.escape(str(x)) if x is not None else ""


def num(x):
    try:
        v = float(x)
        return v
    except (TypeError, ValueError):
        return None


def fmt_pct(v):
    return f"{v:g}%" if v is not None else ""


def conf_badge(c):
    c = (c or "").lower()
    if not c:
        return ""
    return f'<span class="conf {esc(c)}">{esc(c)}</span>'


def refs(source_ids):
    """source_ids -> superscript footnote links [1][2]."""
    if not source_ids:
        return ""
    return "<sup>" + "".join(f'<a class="fn" href="#src{esc(i)}">[{esc(i)}]</a>'
                             for i in source_ids) + "</sup>"


def validate(d):
    """Light checks; print warnings, never raise."""
    warns = []
    ids = {s.get("id") for s in d.get("sources", [])}
    routes = {r.get("name") for r in d.get("tech_routes", [])}

    def chk_ids(sids, where):
        for i in sids or []:
            if i not in ids:
                warns.append(f"{where}: source_id {i} 不在 sources[] 中")

    m = d.get("market", {})
    for k in ("size", "growth"):
        chk_ids(m.get(k, {}).get("source_ids"), f"market.{k}")
    for p in d.get("players", []):
        nm = p.get("name", "?")
        chk_ids(p.get("share", {}).get("source_ids"), f"{nm}.share")
        chk_ids(p.get("biz", {}).get("source_ids"), f"{nm}.biz")
        chk_ids(p.get("tech", {}).get("source_ids"), f"{nm}.tech")
        rt = p.get("tech", {}).get("route")
        if rt and routes and rt not in routes:
            warns.append(f"{nm}.tech.route「{rt}」不在 tech_routes[].name 中")
        if p.get("share", {}).get("pct") is None and nm != "Others":
            warns.append(f"{nm}: share.pct 为空(条形图将跳过该玩家)")
    for t in d.get("trends", []):
        chk_ids(t.get("source_ids"), f"trend「{t.get('trend','?')[:12]}」")
    for w in warns:
        print("WARN:", w)
    if not warns:
        print("validate: OK")
    return warns


# ---------------------------------------------------------------- sections --

def sec_header(d):
    p = [f'<div class="kicker">Competitive Landscape · 玩家图谱</div>',
         f"<h1>{esc(d.get('segment', ''))}</h1>"]
    if d.get("scope_note"):
        p.append(f'<div class="sub">{esc(d["scope_note"])}</div>')
    meta = []
    if d.get("as_of"):
        meta.append("as of " + esc(d["as_of"]))
    if d.get("share_basis"):
        meta.append("份额口径: " + esc(d["share_basis"]))
    if meta:
        p.append(f'<div class="meta">{" &nbsp;|&nbsp; ".join(meta)}</div>')

    m = d.get("market", {})
    chips = []
    sz, gr = m.get("size", {}), m.get("growth", {})
    if sz.get("value"):
        chips.append(('市场规模', f"{esc(sz['value'])} <small>({esc(sz.get('period',''))})</small>"
                      + refs(sz.get("source_ids")) + conf_badge(sz.get("confidence"))))
    if gr.get("value"):
        chips.append(('大盘增速', esc(gr["value"]) + refs(gr.get("source_ids"))
                      + conf_badge(gr.get("confidence"))))
    cc = m.get("concentration", {})
    if cc.get("cr3") or cc.get("cr5"):
        t = " / ".join(x for x in [f"CR3 {esc(cc['cr3'])}" if cc.get("cr3") else "",
                                   f"CR5 {esc(cc['cr5'])}" if cc.get("cr5") else ""] if x)
        trend = {"concentrating": "· 集中化", "stable": "· 稳定", "fragmenting": "· 分散化"}.get(cc.get("trend"), "")
        chips.append(('集中度', f"{t} <small>{trend}</small>"))
    if chips:
        p.append('<div class="stats">' + "".join(
            f'<div class="stat"><div class="k">{k}</div><div class="v">{v}</div></div>'
            for k, v in chips) + "</div>")
    if cc.get("note"):
        p.append(f'<div class="meta">{esc(cc["note"])}</div>')
    return p


def sec_share(d):
    players = [p for p in d.get("players", []) if num(p.get("share", {}).get("pct")) is not None]
    if not players:
        return []
    players.sort(key=lambda p: -num(p["share"]["pct"]))
    mx = max(num(p["share"]["pct"]) for p in players)
    p = ['<h2><span class="tag">P1</span>市占率</h2>', '<div class="bars">']
    for pl in players:
        v = num(pl["share"]["pct"])
        w = max(1.5, v / mx * 100)
        others = pl.get("name") == "Others"
        tier = pl.get("tier", "")
        tbadge = f'<span class="tier {esc(tier)}">{esc(TIER_LBL.get(tier, tier))}</span>' if tier and not others else ""
        sh = pl.get("share", {})
        p.append(
            f'<div class="brow{" others" if others else ""}">'
            f'<div class="bname"><b>{esc(pl.get("name",""))}</b>{tbadge}</div>'
            f'<div class="btrack"><div class="bfill" style="width:{w:.2f}%"></div>'
            f'<span class="bval">{fmt_pct(v)}{refs(sh.get("source_ids"))}</span></div></div>')
    p.append("</div>")
    periods = sorted({h.get("period") for pl in d.get("players", [])
                      for h in pl.get("share_history", []) if h.get("period")})
    if periods:
        p.append('<h3>份额变迁</h3><table><thead><tr><th>玩家</th>'
                 + "".join(f"<th>{esc(t)}</th>" for t in periods)
                 + "<th>当前</th><th>Δ</th></tr></thead><tbody>")
        for pl in players:
            hist = {h.get("period"): num(h.get("pct")) for h in pl.get("share_history", [])}
            if not hist:
                continue
            cur = num(pl["share"]["pct"])
            cells = "".join(f"<td>{fmt_pct(hist.get(t))}</td>" for t in periods)
            first = next((hist[t] for t in periods if hist.get(t) is not None), None)
            if first is not None and cur is not None:
                delta = cur - first
                cls = "up" if delta > 0.5 else ("down" if delta < -0.5 else "flat")
                dtxt = f"{'+' if delta > 0 else ''}{delta:.1f}pct"
            else:
                cls, dtxt = "flat", ""
            p.append(f'<tr><td><b>{esc(pl.get("name",""))}</b></td>{cells}'
                     f'<td>{fmt_pct(cur)}</td><td class="mom {cls}">{dtxt}</td></tr>')
        p.append("</tbody></table>")
    return p


def sec_overview(d):
    players = d.get("players", [])
    if not players:
        return []
    p = ['<h2><span class="tag">P3</span>玩家总览与经营态势</h2>',
         '<table><thead><tr><th>玩家</th><th>定位</th><th>营收(口径)</th>'
         '<th>增速</th><th>毛利</th><th>动能</th></tr></thead><tbody>']
    for pl in players:
        if pl.get("name") == "Others":
            continue
        b = pl.get("biz", {})
        tk = f' <span class="tk">{esc(pl["ticker"])}</span>' if pl.get("ticker") else \
             (' <span class="tk">未上市</span>' if pl.get("listed") == "private" else "")
        rev = esc(b.get("revenue", ""))
        if b.get("period"):
            rev += f' <small>({esc(b["period"])})</small>'
        mom, mcls = MOMENTUM.get(pl.get("momentum"), ("", "flat"))
        p.append(f'<tr><td><b>{esc(pl.get("name",""))}</b>{tk}</td>'
                 f'<td>{esc(pl.get("one_liner",""))}</td>'
                 f'<td>{rev}{refs(b.get("source_ids"))}{conf_badge(b.get("confidence"))}</td>'
                 f'<td>{esc(b.get("growth_yoy",""))}</td><td>{esc(b.get("margin",""))}</td>'
                 f'<td class="mom {mcls}">{esc(mom)}</td></tr>')
    p.append("</tbody></table>")
    return p


def sec_bubble(d):
    pts = []
    for pl in d.get("players", []):
        if pl.get("name") == "Others":
            continue
        x = num(pl.get("share", {}).get("pct"))
        y = num(pl.get("biz", {}).get("growth_pct"))
        if x is None or y is None:
            continue
        pts.append((pl.get("name", ""), x, y, pl.get("momentum", "holding")))
    if len(pts) < 3:
        return []
    W, H, ML, MR, MT, MB = 880, 430, 64, 30, 24, 46
    pw, ph = W - ML - MR, H - MT - MB
    mg = num(d.get("market", {}).get("growth", {}).get("pct"))
    xs = [p[1] for p in pts]
    ys = [p[2] for p in pts] + ([mg] if mg is not None else [])
    xmax = max(xs) * 1.18
    ylo, yhi = min(min(ys), 0), max(max(ys), 0)
    pad = (yhi - ylo) * 0.15 or 5
    ylo, yhi = ylo - pad, yhi + pad

    def X(v): return ML + v / xmax * pw
    def Y(v): return MT + (yhi - v) / (yhi - ylo) * ph

    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="份额-增速气泡图">']
    nx = 5
    for i in range(nx + 1):
        v = xmax / nx * i
        s.append(f'<line x1="{X(v):.1f}" y1="{MT}" x2="{X(v):.1f}" y2="{MT+ph}" class="grid"/>'
                 f'<text x="{X(v):.1f}" y="{H-24}" class="ax" text-anchor="middle">{v:.0f}%</text>')
    for v in _ticks(ylo, yhi, 5):
        s.append(f'<line x1="{ML}" y1="{Y(v):.1f}" x2="{ML+pw}" y2="{Y(v):.1f}" class="grid"/>'
                 f'<text x="{ML-8}" y="{Y(v)+4:.1f}" class="ax" text-anchor="end">{v:g}%</text>')
    if ylo < 0 < yhi:
        s.append(f'<line x1="{ML}" y1="{Y(0):.1f}" x2="{ML+pw}" y2="{Y(0):.1f}" class="zero"/>')
    if mg is not None:
        s.append(f'<line x1="{ML}" y1="{Y(mg):.1f}" x2="{ML+pw}" y2="{Y(mg):.1f}" class="mkt"/>'
                 f'<text x="{ML+pw}" y="{Y(mg)-6:.1f}" class="mktlbl" text-anchor="end">大盘增速 {mg:g}%(低于此线=丢份额)</text>')
    for name, x, y, mom in pts:
        cx, cy = X(x), Y(y)
        s.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="7" class="dot">'
                 f'<title>{esc(name)}: 份额 {x:g}%, 增速 {y:g}%</title></circle>'
                 f'<text x="{cx+11:.1f}" y="{cy+4:.1f}" class="dlbl">{esc(name)}</text>')
    s.append(f'<text x="{ML+pw/2}" y="{H-4}" class="axt" text-anchor="middle">市占率 ({esc(d.get("share_basis",""))})</text>'
             f'<text x="14" y="{MT+ph/2}" class="axt" transform="rotate(-90 14 {MT+ph/2})" text-anchor="middle">营收增速 YoY</text></svg>')
    return ['<h3>份额 × 增速</h3>', '<div class="chart">' + "".join(s) + "</div>",
            '<div class="meta">气泡位置:右上=强者恒强,右下=份额高但失速(格局震中),左上=上位者。</div>']


def _ticks(lo, hi, n):
    import math
    span = hi - lo
    if span <= 0:
        return [lo]
    step = 10 ** math.floor(math.log10(span / n))
    for m in (1, 2, 5, 10):
        if span / (step * m) <= n:
            step *= m
            break
    t, out = math.ceil(lo / step) * step, []
    while t <= hi:
        out.append(round(t, 6))
        t += step
    return out


def sec_routes(d):
    routes = d.get("tech_routes", [])
    if not routes:
        return []
    p = ['<h2><span class="tag">P2</span>技术路径</h2>', '<div class="cards">']
    for r in routes:
        mat = r.get("maturity", "")
        badge = f'<span class="mat {esc(mat)}">{esc(MATURITY.get(mat, mat))}</span>' if mat else ""
        chips = "".join(f'<span class="pchip">{esc(x)}</span>' for x in r.get("players", []))
        outlook = f'<div class="outlook"><span class="lbl">outlook</span>{esc(r["outlook"])}</div>' if r.get("outlook") else ""
        p.append(f'<div class="card"><div class="chead"><b>{esc(r.get("name",""))}</b>{badge}{refs(r.get("source_ids"))}</div>'
                 f'<div class="cdesc">{esc(r.get("description",""))}</div>'
                 f'<div class="chips">{chips}</div>{outlook}</div>')
    p.append("</div>")
    rows = [pl for pl in d.get("players", []) if pl.get("tech", {}).get("route")]
    if rows:
        p.append('<table><thead><tr><th>玩家</th><th>路线</th><th>代际位置</th><th>注记</th></tr></thead><tbody>')
        for pl in rows:
            t = pl["tech"]
            pos = esc(t.get("position", ""))
            cls = "up" if "领先" in pos else ("down" if "落后" in pos else "flat")
            p.append(f'<tr><td><b>{esc(pl.get("name",""))}</b></td><td>{esc(t.get("route",""))}</td>'
                     f'<td class="mom {cls}">{pos}</td><td>{esc(t.get("note",""))}{refs(t.get("source_ids"))}</td></tr>')
        p.append("</tbody></table>")
    return p


def sec_timeline(d):
    tl = d.get("timeline", [])
    if not tl:
        return []
    p = ['<h2><span class="tag">P4</span>发展历史</h2>', '<div class="tl">']
    for e in tl:
        why = f'<div class="why">{esc(e["why_it_matters"])}</div>' if e.get("why_it_matters") else ""
        p.append(f'<div class="tle"><div class="yr">{esc(e.get("year",""))}</div>'
                 f'<div class="evt">{esc(e.get("event",""))}{why}</div></div>')
    p.append("</div>")
    return p


def sec_trends(d):
    tr = d.get("trends", [])
    out = []
    if tr:
        out.append('<h2><span class="tag">P5</span>未来趋势</h2>')
        for t in tr:
            ben = "".join(f'<span class="pchip win">{esc(x)}</span>' for x in t.get("beneficiaries", []))
            risk = "".join(f'<span class="pchip lose">{esc(x)}</span>' for x in t.get("at_risk", []))
            meta = " · ".join(x for x in [esc(t.get("horizon", "")),] if x)
            out.append(f'<div class="card wide"><div class="chead"><b>{esc(t.get("trend",""))}</b>'
                       f'<span class="tk">{meta}</span>{conf_badge(t.get("confidence"))}{refs(t.get("source_ids"))}</div>'
                       f'<div class="cdesc">{esc(t.get("driver",""))}</div>'
                       f'<div class="chips">{"受益 " + ben if ben else ""}{" &nbsp; 承压 " + risk if risk else ""}</div></div>')
    wi = d.get("watch_items", [])
    if wi:
        out.append('<h3>观察信号</h3><ul class="watch">' +
                   "".join(f"<li>{esc(x)}</li>" for x in wi) + "</ul>")
    return out


def sec_profiles(d):
    out = []
    players = [p for p in d.get("players", []) if p.get("name") != "Others"]
    if not players:
        return out
    out.append('<h2><span class="tag">档案</span>玩家小传与证据</h2>')
    for pl in players:
        b, sh, t = pl.get("biz", {}), pl.get("share", {}), pl.get("tech", {})
        body = []
        if pl.get("momentum_why"):
            mom, mcls = MOMENTUM.get(pl.get("momentum"), ("", "flat"))
            body.append(f'<div class="note"><span class="lbl mom {mcls}">{esc(mom)}</span>{esc(pl["momentum_why"])}</div>')
        ev = []
        if sh.get("evidence"):
            ev.append(f'<li><b>份额</b> {conf_badge(sh.get("confidence"))}{esc(sh["evidence"])}{refs(sh.get("source_ids"))}</li>')
        if b.get("trend_note"):
            ev.append(f'<li><b>经营</b> {conf_badge(b.get("confidence"))}{esc(b["trend_note"])}{refs(b.get("source_ids"))}</li>')
        if t.get("note"):
            ev.append(f'<li><b>技术</b> {esc(t["note"])}{refs(t.get("source_ids"))}</li>')
        if ev:
            body.append("<ul>" + "".join(ev) + "</ul>")
        hist = pl.get("history", [])
        if hist:
            body.append('<div class="mini-tl">' + "".join(
                f'<div class="tle"><div class="yr">{esc(h.get("year",""))}</div>'
                f'<div class="evt">{esc(h.get("event",""))}</div></div>' for h in hist) + "</div>")
        hq = f' · {esc(pl["hq"])}' if pl.get("hq") else ""
        out.append(f'<details><summary><b>{esc(pl.get("name",""))}</b>'
                   f'<span class="tk"> {esc(pl.get("ticker",""))}{hq}</span> — {esc(pl.get("one_liner",""))}</summary>'
                   + "".join(body) + "</details>")
    return out


def sec_footer(d):
    out = []
    srcs = d.get("sources", [])
    if srcs:
        out.append('<hr><div class="sources"><b>Sources</b><ol>')
        for s in srcs:
            tier = f'<span class="stier t{esc(s.get("tier",""))}">{esc(s.get("tier",""))}</span>' if s.get("tier") else ""
            date = f' <span class="tk">{esc(s["date"])}</span>' if s.get("date") else ""
            lbl = esc(s.get("label", s.get("url", "")))
            body = f'<a href="{esc(s["url"])}">{lbl}</a>' if s.get("url") else lbl
            out.append(f'<li id="src{esc(s.get("id",""))}" value="{esc(s.get("id",""))}">{tier}{body}{date}</li>')
        out.append("</ol></div>")
    out.append(f'<div class="foot">competitive-landscape · {esc(d.get("segment",""))} · as of {esc(d.get("as_of",""))}</div>')
    return out


def render(d):
    parts = [HEAD.replace("{{TITLE}}", esc(d.get("segment", "Competitive Landscape")))]
    parts += sec_header(d)
    parts += sec_share(d)
    parts += sec_bubble(d)
    parts += sec_overview(d)
    parts += sec_routes(d)
    parts += sec_timeline(d)
    parts += sec_trends(d)
    if d.get("bottom_line"):
        parts.append(f'<h2><span class="tag">P6</span>综合判断</h2>'
                     f'<div class="note big"><span class="lbl">bottom line</span>{esc(d["bottom_line"])}</div>')
    parts += sec_profiles(d)
    parts += sec_footer(d)
    parts.append("</div></body></html>")
    return "\n".join(parts)


HEAD = """<!DOCTYPE html><html lang="zh"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{TITLE}} · 竞争格局</title><style>
:root{--bg:#0f1419;--panel:#1a2129;--panel2:#212b35;--ink:#e6edf3;--muted:#9aa7b4;
--line:#2d3a47;--accent:#4ea1ff;--green:#3fb950;--amber:#d29922;--red:#f85149;}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);
font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Microsoft YaHei",sans-serif;line-height:1.7}
.wrap{max-width:1040px;margin:0 auto;padding:44px 24px 80px}
.kicker{color:var(--accent);font-weight:600;letter-spacing:.08em;font-size:13px;text-transform:uppercase}
h1{font-size:28px;margin:8px 0 6px}.sub{color:var(--muted);font-size:15px}
.meta{color:var(--muted);font-size:13px;margin-top:6px}
h2{font-size:21px;margin:42px 0 10px}h3{font-size:16px;margin:26px 0 8px;color:#cdd9e5}
h2 .tag{display:inline-block;background:var(--accent);color:#04121f;font-size:13px;
font-weight:700;padding:2px 9px;border-radius:6px;margin-right:10px;vertical-align:middle}
.stats{display:flex;gap:12px;flex-wrap:wrap;margin:18px 0 4px}
.stat{background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:10px 16px;min-width:170px}
.stat .k{color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.05em}
.stat .v{font-size:16px;font-weight:600;margin-top:2px}.stat small{color:var(--muted);font-weight:400}
.bars{margin:14px 0}
.brow{display:flex;align-items:center;gap:12px;margin:6px 0}
.brow.others{opacity:.55}
.bname{width:190px;text-align:right;font-size:14px;flex:none}
.btrack{flex:1;display:flex;align-items:center;gap:9px}
.bfill{height:22px;background:var(--accent);border-radius:0 4px 4px 0;min-width:3px}
.bval{font-size:13px;color:var(--ink);font-weight:600;white-space:nowrap}
.tier{font-size:11px;padding:1px 7px;border-radius:20px;margin-left:6px;vertical-align:1px}
.tier.leader{background:rgba(78,161,255,.2);color:#7cc0ff}
.tier.challenger{background:rgba(210,153,34,.2);color:#e3b341}
.tier.niche{background:rgba(154,167,180,.18);color:#cdd9e5}
.tier.entrant{background:rgba(63,185,80,.18);color:#6fdc82}
table{width:100%;border-collapse:collapse;margin:14px 0;font-size:14px}
th,td{border:1px solid var(--line);padding:9px 11px;text-align:left;vertical-align:top}
th{background:var(--panel2);color:#cdd9e5}td small{color:var(--muted)}
.mom.up{color:var(--green);font-weight:600}.mom.down{color:var(--red);font-weight:600}
.mom.flat{color:var(--muted)}
.chart{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px;overflow-x:auto}
.chart svg{width:100%;height:auto;display:block}
.grid{stroke:var(--line);stroke-width:1}.zero{stroke:var(--muted);stroke-width:1.4}
.mkt{stroke:var(--amber);stroke-width:1.6;stroke-dasharray:6 5}
.mktlbl{fill:var(--amber);font-size:12px}
.ax{fill:var(--muted);font-size:11px}.axt{fill:var(--muted);font-size:12.5px}
.dot{fill:var(--accent);stroke:var(--bg);stroke-width:2}
.dlbl{fill:var(--ink);font-size:12.5px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:12px;margin:14px 0}
.card{background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.card.wide{grid-column:1/-1;margin:10px 0}
.chead{display:flex;align-items:center;gap:9px;flex-wrap:wrap}
.cdesc{color:var(--muted);font-size:13.5px;margin:6px 0}
.chips{display:flex;gap:6px;flex-wrap:wrap;align-items:center;font-size:13px;color:var(--muted)}
.pchip{background:rgba(78,161,255,.14);color:#9ecdff;border-radius:20px;padding:2px 11px;font-size:12.5px}
.pchip.win{background:rgba(63,185,80,.16);color:#6fdc82}
.pchip.lose{background:rgba(248,81,73,.16);color:#ff7b72}
.mat{font-size:11px;padding:1px 8px;border-radius:20px}
.mat.mainstream{background:rgba(78,161,255,.2);color:#7cc0ff}
.mat.emerging{background:rgba(63,185,80,.2);color:#6fdc82}
.mat.legacy{background:rgba(154,167,180,.18);color:#9aa7b4}
.outlook{font-size:13px;margin-top:8px;border-top:1px dashed var(--line);padding-top:8px}
.outlook .lbl{color:var(--accent);font-weight:700;font-size:11px;text-transform:uppercase;margin-right:8px}
.tl{border-left:2px solid var(--line);margin:16px 0 16px 6px;padding-left:0}
.tle{display:flex;gap:14px;padding:7px 0 7px 18px;position:relative}
.tle:before{content:"";position:absolute;left:-6px;top:16px;width:9px;height:9px;
border-radius:50%;background:var(--accent);border:2px solid var(--bg)}
.tle .yr{color:var(--accent);font-weight:700;flex:none;width:52px;font-size:14px}
.tle .evt{font-size:14px}.tle .why{color:var(--muted);font-size:13px}
.mini-tl{border-left:2px solid var(--line);margin:10px 0 6px 4px}
.mini-tl .tle{padding:2px 0 2px 16px}.mini-tl .tle:before{top:10px;width:7px;height:7px}
.mini-tl .yr{width:46px;font-size:13px}.mini-tl .evt{font-size:13px}
.watch{font-size:14px}.watch li{margin:4px 0}
details{background:var(--panel);border:1px solid var(--line);border-radius:8px;margin:8px 0;padding:8px 16px}
summary{cursor:pointer;color:#cdd9e5;font-size:14px}
details ul{font-size:13.5px}
.conf{font-size:11px;padding:1px 7px;border-radius:20px;margin-left:5px}
.conf.high{background:rgba(63,185,80,.2);color:#6fdc82}.conf.med{background:rgba(210,153,34,.2);color:#e3b341}
.conf.low{background:rgba(248,81,73,.2);color:#ff7b72}
sup .fn{color:var(--accent);text-decoration:none;font-size:11px;margin-left:1px}
.tk{color:var(--muted);font-size:12.5px;font-weight:400}
.note{background:#1f2d3d;border-left:4px solid var(--accent);border-radius:0 8px 8px 0;
padding:12px 16px;margin:12px 0;font-size:14px}
.note .lbl{color:var(--accent);font-weight:700;font-size:12px;display:block;margin-bottom:3px;
text-transform:uppercase;letter-spacing:.04em}
.note.big{font-size:15px;line-height:1.85}
.sources{font-size:13px;color:var(--muted)}.sources a{color:var(--accent);text-decoration:none}
.sources li{margin:3px 0}
.stier{font-size:10.5px;font-weight:700;padding:0 6px;border-radius:4px;margin-right:7px}
.stier.tA{background:rgba(63,185,80,.2);color:#6fdc82}
.stier.tB{background:rgba(210,153,34,.2);color:#e3b341}
.stier.tC{background:rgba(248,81,73,.2);color:#ff7b72}
hr{border:0;border-top:1px solid var(--line);margin:34px 0}
.foot{color:var(--muted);font-size:13px;margin-top:40px;text-align:center}
</style></head><body><div class="wrap">
"""


def main():
    if len(sys.argv) < 2:
        print("usage: python render.py <landscape.json> [output.html]")
        sys.exit(1)
    src = sys.argv[1]
    with open(src, encoding="utf-8") as f:
        data = json.load(f)
    validate(data)
    out = sys.argv[2] if len(sys.argv) > 2 else src.rsplit(".", 1)[0].replace("_landscape", "") + "_report.html"
    with open(out, "w", encoding="utf-8") as f:
        f.write(render(data))
    print("wrote", out)


if __name__ == "__main__":
    main()
