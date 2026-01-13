from datetime import datetime
from fastapi import APIRouter, HTTPException
from bson import ObjectId
from ..db import get_db
from ..schemas import TradeOrderClose, TradeOrderCreate

router = APIRouter(prefix="/orders", tags=["orders"])

@router.post("/place")
def place(userId: str, payload: TradeOrderCreate):
    db = get_db()
    order = payload.model_dump()
    order.update(
        {
            "userId": userId,
            "status": "PENDING",
            "requestedAt": datetime.utcnow(),
        }
    )
    result = db.trade_orders.insert_one(order)
    order["_id"] = str(result.inserted_id)
    return order

@router.post("/close")
def close(userId: str, payload: TradeOrderClose):
    db = get_db()
    order = db.trade_orders.find_one({"_id": ObjectId(payload.orderId), "userId": userId})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    db.trade_orders.update_one(
        {"_id": order["_id"]},
        {"$set": {"status": "CLOSED", "closedAt": datetime.utcnow()}},
    )
    return {"ok": True}

@router.get("/open")
def open_orders(userId: str):
    db = get_db()
    cursor = db.trade_orders.find({"userId": userId, "status": {"$in": ["PENDING", "SENT", "FILLED"]}})
    items = []
    for order in cursor:
        order["_id"] = str(order["_id"])
        items.append(order)
    return {"items": items}

@router.get("/history")
def history(userId: str, limit: int = 200):
    db = get_db()
    cursor = db.trade_orders.find({"userId": userId}).sort("requestedAt", -1).limit(limit)
    items = []
    for order in cursor:
        order["_id"] = str(order["_id"])
        items.append(order)
    return {"items": items}
