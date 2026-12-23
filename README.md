
# SentinelAI — evaluated, monitored and safely released AI service

A reproducible coursework project implementing a versioned FastAPI sentiment service, MLflow experiment tracking, a golden-set evaluation gate, monitoring/drift simulation, CI tests and rollback. Models are deterministic local/mock models; no API key, cloud account, Docker or GPU is required.

## 1. Architecture and flow

```text
Client -> FastAPI /predict -> active_release.json -> baseline or candidate model
                  |                                  |
                  +--> request log (ID/version/status/latency)
Golden dataset -> evaluate.py -> accuracy + macro-F1 -> release gate
                                     |                    |
                                  MLflow runs        PASS: activate candidate
                                                     FAIL: keep old version
Monitoring simulator -> 40 requests + P95/error rate + input drift -> alert report
Rollback script -> restore baseline 1.0.0 -> health/prediction recovery tests
```

### Components
- `app/main.py`: `/health`, `/predict`, `/release`.
- `app/models.py`: baseline and candidate model implementations.
- `data/golden_dataset.json`: fixed 24-case evaluation dataset.
- `scripts/evaluate.py`: correctness (accuracy) and macro-F1.
- `scripts/train_and_track.py`: two MLflow runs, parameters, metrics and artifacts.
- `scripts/release_gate.py`: threshold gate; only passing candidate is activated.
- `scripts/simulate_monitoring.py`: 40 synthetic requests, error rate, P95 latency and deliberate input drift.
- `scripts/rollback.py`: restores known-good baseline.
- `tests/`: API, schema validation, golden data and release-gate tests.
- `.github/workflows/ci.yml`: GitHub Actions CI workflow.

## 2. Setup (Windows PowerShell)

Install Python 3.11 or 3.12 and Git. Open PowerShell in the extracted project folder:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, use `Set-ExecutionPolicy -Scope Process Bypass` then activate again. On macOS/Linux use `python3 -m venv .venv` and `source .venv/bin/activate`.

## 3. Start the API

```powershell
uvicorn app.main:app --reload
```

Open:
- Health: http://127.0.0.1:8000/health
- Interactive API docs: http://127.0.0.1:8000/docs
- Release status: http://127.0.0.1:8000/release

Example request (PowerShell):
```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/predict `
  -ContentType "application/json" -Body '{"text":"I love this excellent service"}'
```
Invalid input examples: empty text, missing `text`, extra JSON fields, or text longer than 2000 characters. FastAPI/Pydantic returns HTTP 422.

## 4. Evaluate baseline and candidate

Stop the API if it is running (optional; evaluation is independent), then run:

```powershell
python -m scripts.evaluate
```

The fixed 24-case dataset is evaluated against both versions. Metrics:
- Accuracy = correct predictions / all predictions.
- Macro-F1 = unweighted mean of F1 across positive, negative and neutral classes.

Release thresholds are accuracy >= 0.80 and macro-F1 >= 0.75. Reports are written to `reports/evaluation_baseline.json` and `reports/evaluation_candidate.json`. The candidate contains phrase and negation handling and should pass this deliberately small teaching dataset. Do not interpret this toy dataset as evidence of real-world generalization.

## 5. MLflow reproducibility

```powershell
python -m scripts.train_and_track
mlflow ui --backend-store-uri ./mlruns --host 127.0.0.1 --port 5000
```

Open http://127.0.0.1:5000. Two runs are logged: baseline 1.0.0 and candidate 1.0.1. Each records model version, semantic version, prompt version (not applicable for local classifier), Python version, dataset SHA-256, model-code SHA-256, accuracy, macro-F1, gate metric and evaluation artifact. Compare runs in the MLflow UI.

## 6. Safe release gate

```powershell
python -m scripts.release_gate candidate
```

A passing candidate updates `release/active_release.json` to candidate 1.0.1. A failing candidate exits with code 2 and leaves the active release unchanged. To demonstrate a failed gate without damaging the active release:

```powershell
python -m scripts.demo_failed_gate
```

This writes `reports/failed_gate_demo.json` with deliberately failing metric values and confirms the active release is unchanged. The normal candidate evaluation is then used for the successful release.

## 7. Monitoring, alert and drift demonstration

```powershell
python -m scripts.simulate_monitoring
```

This runs 40 deterministic synthetic requests (20 baseline and 20 candidate), calculates error rate and P95 latency, and shifts the input population to long unusual strings to demonstrate drift detection. It writes `reports/monitoring_report.json`. Alert conditions: error rate > 5%, P95 latency > 500 ms, or input-length drift > 75% relative to the reference mean. The simulator's latency values are synthetic, not measured API latency. Live API calls emit structured JSON request logs with request ID, model version, status and latency.

## 8. Tests and CI

```powershell
pytest -q
```

The GitHub Actions workflow installs dependencies, runs tests, evaluates the golden set and executes the candidate release gate on push, pull request and manual dispatch. For local CI-equivalent execution, run the commands above in order.

## 9. Rollback and recovery evidence

After candidate activation, run:

```powershell
python -m scripts.rollback
```

This restores baseline 1.0.0. Then start the API and check `/health` and a positive `/predict` request. Run `pytest -q` again to verify recovery. The release pointer is intentionally a simple local file for this assignment; production systems should use an immutable model registry and deployment orchestrator.

## 10. Git and semantic versioning

```powershell
git init
git add .
git commit -m "feat: initial SentinelAI service and evaluation pipeline"
git tag v1.0.0
```

Candidate is `1.0.1` (patch increment); rollback restores known-good `1.0.0`. After a successful candidate gate, commit generated reports/release state if required by your submission:
```powershell
git add reports release
git commit -m "release: candidate 1.0.1 passed evaluation gate"
```

## 11. Evidence checklist for submission

Regenerate reports and capture your own screenshots:
1. `/docs` showing endpoints and a successful prediction.
2. `/health` showing active model/version.
3. MLflow UI showing two runs and their metrics/artifacts.
4. Evaluation terminal showing baseline/candidate metrics and gate.
5. `failed_gate_demo.json` showing BLOCKED and active release unchanged.
6. Monitoring report showing 40 requests, error rate, P95 and drift alert.
7. Rollback terminal and `/health` after rollback to baseline.
8. `pytest -q` passing and GitHub Actions green run.

Place screenshots in `evidence/screenshots/`. Screenshots are intentionally not fabricated; capture them from your own execution environment.

## Limitations and responsible interpretation

This is a complete educational reference implementation, not a production sentiment model. Its small, hand-authored dataset and lexicon models are intentionally transparent and locally reproducible. The monitoring simulator demonstrates the calculations and alert path, but synthetic latency is not a production SLO measurement. Before real release, use representative labelled data, calibration, security review, authentication/rate limits, persistent telemetry and deployment-specific rollback.
