"""BIDS-like target filename builder."""
from __future__ import annotations

def target_filename(sub: str, ses: str, voi: str, acq: str, typ: str) -> str:
    return f"{sub}_{ses}_voi-{voi}_acq-{acq}_{typ}.nii.gz"
