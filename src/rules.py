"""Deterministic metadata rules for synthetic sidecars."""
from __future__ import annotations

def predict_type(meta: dict) -> str:
    for key in ("SeriesDescription", "ProtocolName", "contrast"):
        val = str(meta.get(key, "")).lower()
        if "t2star" in val or "t2*" in val:
            return "t2star"
        if "t2" in val:
            return "t2w"
        if "t1" in val:
            return "t1"
    return "unknown"

def predict_acq(meta: dict) -> str:
    for key in ("ImageOrientationPatient", "acquisition", "Acq"):
        val = str(meta.get(key, "")).lower()
        if "ax" in val:
            return "axial"
        if "sag" in val:
            return "sagittal"
    # synthetic convention
    orient = meta.get("orientation")
    if orient in ("axial", "sagittal"):
        return orient
    return "unknown"
