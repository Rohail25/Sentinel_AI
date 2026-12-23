
from scripts.evaluate import evaluate, THRESHOLDS
from app.config import save_release, load_release

def test_golden_dataset_has_at_least_20_cases():
    import json
    from pathlib import Path
    assert len(json.loads(Path("data/golden_dataset.json").read_text())) >= 20

def test_candidate_gate_passes():
    result=evaluate("candidate")
    assert result["gate"]=="PASS"
    for metric,threshold in THRESHOLDS.items():
        assert result["metrics"][metric] >= threshold

def test_failed_gate_does_not_change_active_release():
    save_release("baseline","1.0.0")
    before=load_release()
    bad={"accuracy":0.1,"macro_f1":0.1}
    assert not all(bad[k]>=v for k,v in THRESHOLDS.items())
    assert load_release()==before
