class RuleEngine:
    """
    规则引擎：规则以 JSON 存储，支持按焊缝类型、焊口类别(FW/SW)、寸径范围等匹配，
    返回应检测的 test_type 与 coverage_pct（百分比或绝对数量）。
    """
    def __init__(self, templates):
        # templates: list of dict, 每个 dict 包含 rule_json 的结构
        self.templates = templates or []

    def evaluate(self, weld):
        matches = []
        for tpl in self.templates:
            r = tpl.get("rule_json", {})
            types = r.get("weld_types")
            if types and weld.get("weld_type") not in types:
                continue
            dmin = r.get("diameter_min")
            dmax = r.get("diameter_max")
            d = weld.get("diameter_inch")
            if d is not None:
                if dmin is not None and d < dmin:
                    continue
                if dmax is not None and d > dmax:
                    continue
            tests = r.get("tests", [])
            for t in tests:
                matches.append({
                    "test_type": t.get("test_type"),
                    "coverage_pct": t.get("coverage_pct")
                })
        return matches


# 默认模板示例
default_templates = [
    {
        "name": "ASME_butt_default",
        "rule_json": {
            "weld_types": ["butt", "FW"],
            "tests": [
                {"test_type": "RT", "coverage_pct": 10},
                {"test_type": "UT", "coverage_pct": 5}
            ]
        }
    },
    {
        "name": "ASME_fillet_default",
        "rule_json": {
            "weld_types": ["fillet", "SW"],
            "tests": [
                {"test_type": "PT", "coverage_pct": 2}
            ]
        }
    }
]
