from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Orders API", version="1.0.0")
ORDERS = {1: {"id": 1, "total": 150000, "status": "delivered"}}


def require_token(authorization: str = Header(...)) -> str:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail={"code": "UNAUTHORIZED", "message": "Token tidak valid"})
    return authorization[7:]


class RefundIn(BaseModel):
    reason: str


@app.get("/orders/{order_id}")
def get_order(order_id: int, token: str = Depends(require_token)):
    if order_id not in ORDERS:
        raise HTTPException(status_code=404, detail={"code": "ORDER_NOT_FOUND", "message": "Pesanan tidak ditemukan"})
    return ORDERS[order_id]


@app.post("/orders/{order_id}/refund", status_code=201)
def refund(order_id: int, body: RefundIn, token: str = Depends(require_token)):
    order = ORDERS.get(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail={"code": "ORDER_NOT_FOUND", "message": "Pesanan tidak ditemukan"})
    if order["status"] != "delivered":
        raise HTTPException(status_code=422, detail={"code": "REFUND_NOT_ALLOWED", "message": "Belum diterima"})
    return {"order_id": order_id, "status": "refund_requested", "reason": body.reason}
