from fastapi import FastAPI,  HTTPException
from pydantic import BaseModel

app = FastAPI(title="Order Service", version="1.0.0")

orders_db = [
    {"id": 101, "item": "Laptop", "quantity": 1, "status": "shipped"},
    {"id": 102, "item": "Monitor", "quantity": 2, "status": "processing"},
]
is_ready = True
request_count = 0

class OrderCreate(BaseModel):
    item: str
    quantity: int = 1

@app.get("/")
def root():
    global request_count
    request_count += 1
    return {"service": "order-service", "status": "running", "total_orders": len(orders_db)}

@app.get("/healthz")
def liveness():
    return {"status": "alive"}

@app.get("/readyz")
def readiness():
    if not is_ready:
        raise HTTPException(status_code=503, detail="Service not ready")
    return {"status": "ready"}

@app.post("/toggle-ready")
def toggle_ready():
    global is_ready
    is_ready = not is_ready
    return {"is_ready": is_ready}

@app.get("/orders")
def get_orders():
    global request_count
    request_count += 1
    return {"orders": orders_db}

@app.post("/orders", status_code=201)
def create_order(order: OrderCreate):
    global request_count
    request_count += 1
    new_order = {
        "id": len(orders_db) + 101,
        "item": order.item,
        "quantity": order.quantity,
        "status": "confirmed",
    }
    orders_db.append(new_order)
    return new_order
# CI/CD OIDC verified
# OIDC thumbprint fixed
# OIDC exact sub claim verified
# trigger full green pipeline
