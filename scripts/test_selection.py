#!/usr/bin/env python3
from pathlib import Path
import json
from choose_layout import recommend

root = Path(__file__).resolve().parents[1]
for file, expected in [
    ("data_trend.json", {"H", "A"}),
    ("algorithm_pipeline.json", {"C"}),
    ("algorithm_architecture.json", {"E"}),
]:
    spec = json.loads((root / "examples" / file).read_text(encoding="utf-8"))
    res = recommend(spec)
    best = res["layout_candidates"][0]["id"]
    assert best in expected, f"{file}: expected {expected}, got {best}"
    print(f"PASS {file} -> {best}")
