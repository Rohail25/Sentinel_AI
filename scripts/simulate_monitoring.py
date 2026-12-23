
import json, random, statistics
from pathlib import Path
from app.config import ROOT, REPORT_DIR
from app.monitoring import summarize, detect_input_drift
from app.models import predict

def main():
    random.seed(7)
    golden = json.loads((ROOT/"data/golden_dataset.json").read_text())
    reference = [x["text"] for x in golden[:20]]
    # 40 simulated successful requests, then a deliberately shifted long-input population.
    records=[]
    for i in range(40):
        text = golden[i % len(golden)]["text"]
        version = "baseline" if i < 20 else "candidate"
        predict(text,version)
        records.append({"request_id":f"sim-{i+1:03d}","model_version":version,"status":"success",
                        "latency_ms":round(random.uniform(7,28),3),"input_chars":len(text),"input_tokens":len(text.split())})
    shifted = [(" ".join(["unusual"]*55) + f" drift sample {i}") for i in range(12)]
    drift, drift_details = detect_input_drift(reference, shifted)
    summary = summarize(records, drift)
    summary["drift_details"]=drift_details
    summary["simulated_requests"]=records
    summary["note"]="Synthetic monitoring demonstration; latency is simulated and not a production benchmark."
    REPORT_DIR.mkdir(exist_ok=True)
    (REPORT_DIR/"monitoring_report.json").write_text(json.dumps(summary,indent=2))
    print(json.dumps({k:v for k,v in summary.items() if k!="simulated_requests"},indent=2))
if __name__ == "__main__": main()
