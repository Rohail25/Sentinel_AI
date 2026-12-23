
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
REPORT_DIR = ROOT / "reports"
ARTIFACT_DIR = ROOT / "mlruns"
RELEASE_FILE = ROOT / "release" / "active_release.json"

def load_release():
    RELEASE_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not RELEASE_FILE.exists():
        save_release("baseline", "1.0.0")
    return json.loads(RELEASE_FILE.read_text(encoding="utf-8"))

def save_release(version: str, semver: str):
    RELEASE_FILE.parent.mkdir(parents=True, exist_ok=True)
    RELEASE_FILE.write_text(json.dumps({"active_model": version, "semver": semver}, indent=2), encoding="utf-8")
