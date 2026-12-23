
import time, uuid
from fastapi import FastAPI, HTTPException
from app.schemas import PredictRequest, PredictResponse
from app.config import load_release
from app.models import predict
from app.monitoring import log_request

app = FastAPI(title="SentinelAI Service", version="1.0.0",
              description="Versioned local AI sentiment service with a safe release gate.")

@app.get("/health")
def health():
    release = load_release()
    return {"status": "healthy", "active_model": release["active_model"], "semver": release["semver"]}

@app.post("/predict", response_model=PredictResponse)
def predict_endpoint(payload: PredictRequest):
    request_id = str(uuid.uuid4())
    start = time.perf_counter()
    release = load_release()
    version = release["active_model"]
    try:
        label, confidence = predict(payload.text, version)
        latency = (time.perf_counter() - start) * 1000
        log_request(request_id, version, "success", latency, payload.text)
        return PredictResponse(request_id=request_id, model_version=version,
                               prediction=label, confidence=confidence, status="success",
                               latency_ms=round(latency, 3))
    except Exception as exc:
        latency = (time.perf_counter() - start) * 1000
        log_request(request_id, version, "error", latency, payload.text)
        raise HTTPException(status_code=500, detail=str(exc))

@app.get("/release")
def release_status():
    return load_release()
