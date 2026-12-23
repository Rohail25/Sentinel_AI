
from fastapi.testclient import TestClient
from app.main import app
from app.config import save_release

client=TestClient(app)
def test_health():
    response=client.get("/health")
    assert response.status_code==200
    assert response.json()["status"]=="healthy"

def test_predict_valid():
    save_release("baseline","1.0.0")
    response=client.post("/predict",json={"text":"I love this excellent service"})
    assert response.status_code==200
    data=response.json()
    assert data["prediction"]=="positive"
    assert data["request_id"] and data["model_version"]=="baseline"
    assert data["status"]=="success"

def test_predict_empty_text_rejected():
    response=client.post("/predict",json={"text":""})
    assert response.status_code==422

def test_predict_extra_field_rejected():
    response=client.post("/predict",json={"text":"hello","unexpected":"no"})
    assert response.status_code==422
