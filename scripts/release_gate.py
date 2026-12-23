
import json, sys
from pathlib import Path
from app.config import ROOT, load_release, save_release
from scripts.evaluate import evaluate

def main():
    target = sys.argv[1] if len(sys.argv)>1 else "candidate"
    semver = "1.0.0" if target=="baseline" else "1.0.1"
    result = evaluate(target)
    report = ROOT/"reports"/f"release_gate_{target}.json"
    report.parent.mkdir(exist_ok=True); report.write_text(json.dumps(result,indent=2))
    print(f"Candidate {target}: {result['gate']} metrics={result['metrics']}")
    if result["gate"] != "PASS":
        print("RELEASE BLOCKED: thresholds not met. Active release unchanged.")
        return 2
    save_release(target, semver)
    print(f"RELEASED {target} ({semver})")
    return 0
if __name__ == "__main__": sys.exit(main())
