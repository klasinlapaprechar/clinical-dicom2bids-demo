from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.pipeline import run

def test_manifest_rows():
    m = run(ROOT / "configs/demo-mock.yaml")
    text = m.read_text()
    assert "sub-demo001" in text
    assert "voi-" in text
    assert text.count("\n") >= 3
