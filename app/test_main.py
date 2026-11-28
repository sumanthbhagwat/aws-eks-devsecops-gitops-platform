from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_liveness():
    res = client.get("/healthz")
    assert res.status_code == 200

def test_readiness():
    res = client.get("/readyz")
    assert res.status_code == 200

def test_create_and_list_orders():
    res = client.post("/orders", json={"item": "Keyboard", "quantity": 3})
    assert res.status_code == 201
    assert res.json()["item"] == "Keyboard"
    list_res = client.get("/orders")
    assert len(list_res.json()["orders"]) >= 3
