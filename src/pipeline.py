"""Orchestrate mock DICOM/NIfTI→BIDS manifest generation."""
from __future__ import annotations
import csv, json
from pathlib import Path
import yaml
from .rules import predict_type, predict_acq
from .anatomy_mock import predict_voi
from .bids_naming import target_filename

def run(config_path: str | Path) -> Path:
    cfg = yaml.safe_load(Path(config_path).read_text())
    inp = Path(config_path).resolve().parent.parent / cfg["input_dir"] if not Path(cfg["input_dir"]).is_absolute() else Path(cfg["input_dir"])
    # resolve relative to repo root
    root = Path(config_path).resolve().parents[1]
    inp = root / cfg["input_dir"]
    out = root / cfg["output_dir"]
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for meta_path in sorted(inp.glob("**/*.json")):
        meta = json.loads(meta_path.read_text())
        typ = predict_type(meta) if cfg["checks"]["metadata_rules"] else "unknown"
        acq = predict_acq(meta) if cfg["checks"]["metadata_rules"] else "unknown"
        present = meta.get("mock_vertebrae", [])
        voi = predict_voi(present, cfg.get("threshold_pct", 0.15)) if cfg["checks"]["anatomy_mock"] else "unknown"
        sub = meta.get("sub", "sub-demo001")
        ses = meta.get("ses", "ses-20260101")
        tgt = target_filename(sub, ses, voi, acq, typ)
        rows.append({
            "source_sidecar": str(meta_path.relative_to(root)),
            "predicted_voi": voi,
            "predicted_acq": acq,
            "predicted_type": typ,
            "target_filename": tgt,
            "errors": "",
        })
    manifest = out / "manifest.csv"
    with manifest.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    return manifest
