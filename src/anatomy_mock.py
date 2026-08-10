"""Mock vertebral coverage → VOI label (stands in for TotalSegmentator)."""
from __future__ import annotations

REGIONS = {
    "cervical": [f"C{i}" for i in range(1, 8)],
    "thoracic": [f"T{i}" for i in range(1, 13)],
    "lumbar": [f"L{i}" for i in range(1, 6)],
}

def predict_voi(present: list[str], threshold: float = 0.15) -> str:
    present_set = set(present)
    scores = {}
    for region, labels in REGIONS.items():
        scores[region] = sum(1 for L in labels if L in present_set) / len(labels)
    hit = [r for r, s in scores.items() if s >= threshold]
    if not hit:
        return max(scores, key=scores.get)
    # joint calls when multiple regions clear threshold
    order = [r for r in ("cervical", "thoracic", "lumbar") if r in hit]
    return "-".join(order)
