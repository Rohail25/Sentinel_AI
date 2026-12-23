
from pydantic import BaseModel, Field, ConfigDict

class PredictRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str = Field(min_length=1, max_length=2000)

class PredictResponse(BaseModel):
    request_id: str
    model_version: str
    prediction: str
    confidence: float
    status: str
    latency_ms: float
