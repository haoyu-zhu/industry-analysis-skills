"""证据库管理：登记/去重/引用脚注/统计 source_type 与英文源占比。

证据驱动铁律的执行者。A–F 各类里的数字字段用 evidence_id 指向这里。
不联网、不抽数——只管理与统计。抽数由调用方 LLM 用 WebSearch 完成后写进 instance。
"""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Optional

# 四档可信度（与 SKILL.md §1 / reference/sources.md 一致）
SOURCE_TYPES = ["拆解实测", "财报实数", "研报估算", "LLM估算"]
HIGH_CONF_TYPES = {"拆解实测", "财报实数"}
CONF_RANK = {"高": 3, "中": 2, "低": 1}


@dataclass
class Evidence:
    id: str
    claim: str
    value: Optional[float] = None
    unit: str = ""
    source_type: str = "LLM估算"
    source_ref: str = ""
    lang: str = ""          # 中 / 英
    as_of: str = ""
    confidence: str = "低"
    scope: str = ""          # 公司整体 / 业务分部:<名> / 单机 / 行业
    note: str = ""

    def __post_init__(self):
        if self.source_type not in SOURCE_TYPES:
            raise ValueError(f"非法 source_type: {self.source_type}（应为 {SOURCE_TYPES}）")
        if self.lang not in ("", "中", "英"):
            raise ValueError(f"lang 应为 中/英: {self.lang}")


class EvidenceLedger:
    def __init__(self):
        self._items: dict[str, Evidence] = {}

    @classmethod
    def from_list(cls, rows: list[dict]) -> "EvidenceLedger":
        led = cls()
        for r in rows:
            r = {k: v for k, v in r.items() if not k.startswith("_")}
            led.add(Evidence(**r))
        return led

    def add(self, ev: Evidence) -> str:
        if ev.id in self._items:
            raise ValueError(f"重复证据 id: {ev.id}")
        self._items[ev.id] = ev
        return ev.id

    def get(self, eid: str) -> Optional[Evidence]:
        return self._items.get(eid)

    def all(self) -> list[Evidence]:
        # 按 E 后数字排序
        def k(e):
            try:
                return int(e.id.lstrip("Ee"))
            except ValueError:
                return 1 << 30
        return sorted(self._items.values(), key=k)

    # ---- 校验 ----
    def check_refs(self, referenced_ids: set[str]) -> list[str]:
        """返回被引用但不存在的 id（断链）。"""
        return sorted(referenced_ids - set(self._items))

    def unused(self, referenced_ids: set[str]) -> list[str]:
        return sorted(set(self._items) - referenced_ids)

    # ---- 统计（报告头部用）----
    def stats(self) -> dict:
        items = self.all()
        n = len(items) or 1
        by_type = {t: 0 for t in SOURCE_TYPES}
        for e in items:
            by_type[e.source_type] += 1
        n_en = sum(1 for e in items if e.lang == "英")
        n_cn = sum(1 for e in items if e.lang == "中")
        n_lang_known = n_en + n_cn or 1
        high = sum(by_type[t] for t in HIGH_CONF_TYPES)
        return {
            "total": len(items),
            "by_type": by_type,
            "high_conf_pct": round(100 * high / n, 1),          # 拆解实测+财报实数 占比
            "estimate_pct": round(100 * by_type["LLM估算"] / n, 1),
            "english_pct": round(100 * n_en / n_lang_known, 1),  # 英文源占比（需≥50）
            "english_ok": (100 * n_en / n_lang_known) >= 50.0,
        }

    def citations(self) -> list[dict]:
        """生成参考文献条目（[E##]）。"""
        out = []
        for e in self.all():
            out.append({
                "id": e.id,
                "text": f"{e.source_ref}" + (f"（{e.as_of}）" if e.as_of else ""),
                "source_type": e.source_type,
                "lang": e.lang,
                "confidence": e.confidence,
            })
        return out

    def to_rows(self) -> list[dict]:
        return [asdict(e) for e in self.all()]


def collect_referenced_ids(obj) -> set[str]:
    """递归扫描 A–F 实例，收集所有 *_evidence_id / evidence_id 值。"""
    found: set[str] = set()

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k.endswith("evidence_id") and isinstance(v, str) and v and v != "E#":
                    found.add(v)
                else:
                    walk(v)
        elif isinstance(o, list):
            for x in o:
                walk(x)

    walk(obj)
    return found


if __name__ == "__main__":  # 自测
    led = EvidenceLedger.from_list([
        {"id": "E1", "claim": "x", "value": 22.0, "unit": "%", "source_type": "财报实数",
         "source_ref": "Goertek 2024 Annual Report", "lang": "英", "confidence": "高"},
        {"id": "E2", "claim": "y", "value": 12.5, "unit": "USD", "source_type": "拆解实测",
         "source_ref": "TechInsights teardown", "lang": "英", "confidence": "高"},
        {"id": "E3", "claim": "z", "value": 18.0, "unit": "%", "source_type": "研报估算",
         "source_ref": "中信证券研报", "lang": "中", "confidence": "中"},
    ])
    print(led.stats())
    assert led.stats()["english_ok"] is True
    print("evidence.py self-test OK")
