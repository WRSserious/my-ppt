#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Explainable PPT layout screening. Not a substitute for inspecting source data or rendering slides.

Usage: python scripts/choose_layout.py examples/data_trend.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

LABELS = {
    "A": "核心聚焦",
    "B": "左右对照",
    "C": "顺序流程（含分支/反馈子型）",
    "D": "中心辐射",
    "E": "分层架构",
    "F": "矩阵分类",
    "G": "并列分组",
    "H": "主图与细节",
}

# Relationship affinity: 0 to 5. A geometry is not the same as a chart type.
AFFINITY = {
    "single_focus": {"A": 5, "H": 4, "B": 1, "C": 1, "D": 2, "E": 1, "F": 1, "G": 2},
    "contrast": {"A": 2, "B": 5, "C": 1, "D": 1, "E": 2, "F": 4, "G": 4, "H": 4},
    "sequence": {"A": 1, "B": 1, "C": 5, "D": 1, "E": 4, "F": 1, "G": 2, "H": 3},
    "cycle": {"A": 1, "B": 1, "C": 5, "D": 4, "E": 3, "F": 1, "G": 1, "H": 3},
    "parallel": {"A": 1, "B": 4, "C": 1, "D": 3, "E": 2, "F": 3, "G": 5, "H": 3},
    "hierarchy": {"A": 2, "B": 2, "C": 2, "D": 4, "E": 5, "F": 3, "G": 2, "H": 4},
    "part_whole": {"A": 2, "B": 2, "C": 1, "D": 5, "E": 4, "F": 2, "G": 3, "H": 4},
    "matrix": {"A": 1, "B": 3, "C": 1, "D": 1, "E": 3, "F": 5, "G": 3, "H": 4},
    "overview_detail": {"A": 4, "B": 3, "C": 2, "D": 2, "E": 3, "F": 2, "G": 2, "H": 5},
    "trend": {"A": 4, "B": 3, "C": 1, "D": 1, "E": 1, "F": 3, "G": 2, "H": 5},
    "correlation": {"A": 4, "B": 3, "C": 1, "D": 1, "E": 1, "F": 4, "G": 2, "H": 5},
    "tradeoff": {"A": 3, "B": 4, "C": 1, "D": 2, "E": 2, "F": 4, "G": 3, "H": 5},
}

# Top chart/diagram format is chosen independently of the page layout.
VISUALS = {
    "rank": ("排序水平条形图", "同指标点图/配对点图"),
    "compare": ("统一尺度的条形图或点图", "配对差异图"),
    "trend": ("时间/规模折线或散点图", "有重复实验时增加误差带"),
    "distribution": ("箱线图或直方图", "有逐样本数据时可加散点"),
    "correlation": ("散点图", "说明相关不代表因果"),
    "composition": ("堆叠条形图", "只对可加和的互斥构成使用 100% 比例"),
    "parameters": ("热力图或分面图", "固定色标并解释条件"),
    "tradeoff": ("双指标散点/帕累托图", "明确最优方向和单位"),
    "exact": ("表格", "保留精确值和单位"),
    "execution": ("流程/状态图", "明确输入输出、分支和终止"),
    "architecture": ("分层模块/接口图", "明确模块边界和角色"),
    "mechanism": ("关键公式+机制细节图", "列明数学符号、约束和假设"),
    "proof": ("不变量/证明义务 DAG", "区分证明与实验支持"),
}

# These are intentionally modest heuristics. Actual readability must be confirmed in a rendered slide.
REASONS = {
    "A": "适合单个重要论点和主证据",
    "B": "适合在相同指标/条件下直接比较对象",
    "C": "适合呈现真实步骤、依赖、决策或循环",
    "D": "适合多模块围绕同一个核心的结构",
    "E": "适合组件层级、角色及接口关系",
    "F": "适合真实的二维分类或参数格局",
    "G": "适合同层级而无严格依赖的多项工作",
    "H": "适合复杂主证据以及重点细节解读",
}


def score(layout: str, spec: dict) -> tuple[float, list[str]]:
    rel = spec["relationship"]
    n = spec["visual_count"]
    density = spec["density"]
    focus = spec.get("evidence_priority", "balanced")
    sem = AFFINITY[rel][layout]
    clarity = min(5, max(0, sem + (0.3 if layout in ("A", "H") and focus == "single" else 0)))
    readability = 4.3
    completeness = 4.5
    balance = 4.2
    template = 4.0
    notes = [REASONS[layout]]

    if n > 4 and layout in ("A", "B", "D", "G"):
        readability -= 1.4
        notes.append("证据多，需合并分组或拆页")
    if density == "high":
        readability -= 1.0
        if layout in ("H", "A"):
            readability += 0.6
        if layout in ("D", "F", "G"):
            readability -= 0.5
        notes.append("复杂科学图表应优先放大")
    if focus == "single":
        if layout in ("A", "H"):
            balance += 0.7
        elif layout in ("F", "G", "D"):
            balance -= 0.8
    elif layout in ("B", "G", "F"):
        balance += 0.2
    if n == 1 and layout in ("F", "G", "D"):
        completeness -= 1.0
    if spec.get("existing_template", False) and layout in ("D", "F"):
        template -= 0.4  # complex custom layouts may clash with legacy templates

    values = (sem, clarity, max(0, readability), max(0, completeness), max(0, balance), max(0, template))
    weights = (30, 20, 20, 15, 10, 5)
    total = sum(min(v, 5) / 5 * w for v, w in zip(values, weights))
    return round(total, 1), notes


def recommend(spec: dict) -> dict:
    required = {"intent", "material_type", "relationship", "visual_count", "density"}
    missing = required.difference(spec)
    if missing:
        raise ValueError("Missing required fields: " + ", ".join(sorted(missing)))
    if spec["relationship"] not in AFFINITY:
        raise ValueError("Unsupported relationship: " + str(spec["relationship"]))
    if not isinstance(spec["visual_count"], int) or spec["visual_count"] < 1:
        raise ValueError("visual_count must be a positive integer")
    if spec["density"] not in ("low", "medium", "high"):
        raise ValueError("density must be low, medium or high")
    if spec.get("evidence_priority", "balanced") not in ("single", "balanced"):
        raise ValueError("evidence_priority must be single or balanced")
    ranks = []
    for lid in LABELS:
        val, notes = score(lid, spec)
        ranks.append({"id": lid, "name": LABELS[lid], "score": val, "why": "; ".join(notes)})
    ranks.sort(key=lambda x: (-x["score"], x["id"]))
    intent = spec["intent"]
    notes = []
    if spec["density"] == "high" and spec["visual_count"] >= 4:
        notes.append("高密度主图/多图容易影响坐标与图例可读性：优先考虑概览页+细节页。")
    if spec["visual_count"] >= 7:
        notes.append("独立证据达到 7 个或更多：优先合并为研究阶段或拆页，而非机械宫格。")
    if spec["relationship"] in ("contrast", "parallel"):
        notes.append("对照与并列不同；只有存在真实依赖时才画箭头。")
    if spec.get("requires_exact_values", False):
        notes.append("需保留精确数值：表格或注释页应能复核全部关键值、单位与条件。")
    return {
        "purpose": spec.get("message", ""),
        "suggested_information_encoding": list(VISUALS.get(intent, ("需根据具体内容选择数据图/算法图",))),
        "layout_candidates": ranks[:3],
        "review_required": True,
        "warnings": notes,
        "disclaimer": "启发式初筛；必须核对原始数据与算法语义，并以渲染后的真实可读性和 P0 门槛为最终标准。",
    }


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: choose_layout.py <slide_brief.json>")
    path = Path(sys.argv[1])
    payload = json.loads(path.read_text(encoding="utf-8"))
    print(json.dumps(recommend(payload), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
