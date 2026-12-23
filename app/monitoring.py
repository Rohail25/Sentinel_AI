
import json, logging, math, statistics, time
from collections import Counter
from pathlib import Path

LOG = logging.getLogger("ai_service.requests")
LOG.setLevel(logging.INFO)
if not LOG.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    LOG.addHandler(handler)

def log_request(request_id, version, status, latency_ms, text):
    record = {"timestamp": time.time(), "request_id": request_id, "model_version": version,
              "status": status, "latency_ms": round(latency_ms, 3),
              "input_chars": len(text), "input_tokens": len(text.split())}
    LOG.info(json.dumps(record))
    return record

def percentile(values, p):
    if not values: return 0.0
    xs = sorted(values)
    idx = max(0, min(len(xs)-1, math.ceil((p/100)*len(xs))-1))
    return float(xs[idx])

def summarize(records, drift_alert=False):
    total = len(records)
    errors = sum(r["status"] != "success" for r in records)
    latencies = [r["latency_ms"] for r in records]
    result = {"requests": total, "errors": errors,
              "error_rate": errors/total if total else 0.0,
              "p95_latency_ms": percentile(latencies, 95),
              "drift_detected": bool(drift_alert)}
    alerts = []
    if result["error_rate"] > 0.05: alerts.append("ERROR_RATE_ABOVE_5_PERCENT")
    if result["p95_latency_ms"] > 500: alerts.append("P95_LATENCY_ABOVE_500_MS")
    if drift_alert: alerts.append("INPUT_DRIFT_DETECTED")
    result["alerts"] = alerts
    return result

def detect_input_drift(reference_texts, current_texts):
    """Simple transparent drift check: compare mean input length using relative change."""
    if not reference_texts or not current_texts: return False, {"reason": "insufficient_data"}
    ref = statistics.mean(len(x.split()) for x in reference_texts)
    cur = statistics.mean(len(x.split()) for x in current_texts)
    ratio = abs(cur-ref) / max(ref, 1.0)
    return ratio > 0.75, {"reference_mean_tokens": round(ref, 3),
                          "current_mean_tokens": round(cur, 3), "relative_change": round(ratio, 3),
                          "threshold": 0.75}
