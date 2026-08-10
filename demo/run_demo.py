#!/usr/bin/env python3
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.pipeline import run

def main():
    manifest = run(Path(__file__).resolve().parents[1] / "configs/demo-mock.yaml")
    print(f"demo ok — wrote {manifest}")
    print(manifest.read_text())

if __name__ == "__main__":
    main()
