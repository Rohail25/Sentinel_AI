
import json, hashlib, platform, subprocess, sys
from pathlib import Path
from sklearn.metrics import accuracy_score, f1_score, classification_report
from app.models import predict
from app.config import ROOT, REPORT_DIR

THRESHOLDS = {"accuracy": 0.80, "macro_f1": 0.75}
def evaluate(version):
    cases = json.loads((ROOT/"data/golden_dataset.json").read_text())
    y_true = [x["label"] for x in cases]
    y_pred = [predict(x["text"], version)[0] for x in cases]
    metrics = {"accuracy": accuracy_score(y_true, y_pred),
               "macro_f1": f1_score(y_true, y_pred, labels=["negative","neutral","positive"], average="macro", zero_division=0)}
    passed = all(metrics[k] >= v for k,v in THRESHOLDS.items())
    return {"model_version":version,"cases":len(cases),"metrics":metrics,"thresholds":THRESHOLDS,
            "gate":"PASS" if passed else "BLOCKED","predictions":[{"id":c["id"],"expected":t,"predicted":p} for c,t,p in zip(cases,y_true,y_pred)],
            "classification_report":classification_report(y_true,y_pred,zero_division=0,output_dict=True)}
def main():
    REPORT_DIR.mkdir(exist_ok=True)
    outputs = [evaluate("baseline"), evaluate("candidate")]
    for item in outputs:
        path = REPORT_DIR/f"evaluation_{item['model_version']}.json"
        path.write_text(json.dumps(item,indent=2))
        print(item["model_version"], item["metrics"], item["gate"])
    print("Comparison:", {x["model_version"]:x["metrics"] for x in outputs})
    return 0 if outputs[1]["gate"] == "PASS" else 2
if __name__ == "__main__": sys.exit(main())
