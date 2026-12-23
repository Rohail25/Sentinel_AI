
"""Demonstrates a blocked release without modifying the active release."""
import json
from app.config import load_release
from scripts.evaluate import THRESHOLDS
def main():
    active = load_release()
    deliberately_bad_metrics = {"accuracy":0.25,"macro_f1":0.20}
    passed = all(deliberately_bad_metrics[k] >= v for k,v in THRESHOLDS.items())
    result = {"candidate":"candidate-demo-bad","metrics":deliberately_bad_metrics,
              "thresholds":THRESHOLDS,"gate":"PASS" if passed else "BLOCKED",
              "active_release_unchanged":load_release()==active}
    from pathlib import Path
    p=Path("reports/failed_gate_demo.json"); p.parent.mkdir(exist_ok=True); p.write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
if __name__ == "__main__": main()
