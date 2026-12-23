
"""Reproducible MLflow experiment: evaluates baseline and candidate, logs params/metrics/artifacts."""
import json, hashlib, subprocess, platform
from pathlib import Path
import mlflow
from sklearn.metrics import accuracy_score, f1_score
from app.models import predict
from app.config import ROOT
from scripts.evaluate import evaluate

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    # mlflow.set_tracking_uri((ROOT/"mlruns").as_uri())
    # Use SQLite as the MLflow tracking backend
    database_path = ROOT / "mlflow.db"

    tracking_uri = f"sqlite:///{database_path.as_posix()}"

    mlflow.set_tracking_uri(tracking_uri)

    # Store experiment artifacts locally
    mlflow.set_experiment("sentinelai-release-evaluation")
    # mlflow.set_experiment("sentinelai-release-evaluation")
    data_path = ROOT/"data/golden_dataset.json"
    code_hash = sha(ROOT/"app/models.py")
    data_hash = sha(data_path)
    for version in ("baseline","candidate"):
        result = evaluate(version)
        with mlflow.start_run(run_name=f"{version}-1.0.{'0' if version=='baseline' else '1'}"):
            mlflow.log_params({"model_version":version,"semver":"1.0.0" if version=="baseline" else "1.0.1",
                               "prompt_version":"not_applicable_local_model_v1","dataset_sha256":data_hash,
                               "model_code_sha256":code_hash,"python_version":platform.python_version()})
            mlflow.log_metrics(result["metrics"])
            mlflow.log_metric("gate_passed", 1 if result["gate"]=="PASS" else 0)
            artifact = ROOT/"reports"/f"evaluation_{version}.json"
            artifact.parent.mkdir(exist_ok=True)
            artifact.write_text(json.dumps(result,indent=2))
            mlflow.log_artifact(str(artifact), artifact_path="evaluation")
            mlflow.log_text(json.dumps({"code_sha256":code_hash,"data_sha256":data_hash}),"reproducibility/hashes.json")
            print(f"Logged {version}: {result['metrics']} gate={result['gate']}")
if __name__ == "__main__": main()
