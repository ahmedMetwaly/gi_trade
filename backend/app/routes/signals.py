from fastapi import APIRouter
from ..db import get_db

router = APIRouter(prefix="/signals", tags=["signals"])

@router.get("/latest")
def latest(symbol: str, tf: str):
    db = get_db()
    signal = db.signals.find_one({"symbol": symbol, "timeframe": tf}, sort=[("createdAt", -1)])
    if not signal:
        return None
    signal["_id"] = str(signal["_id"])
    return signal

@router.get("/history")
def history(symbol: str, tf: str, limit: int = 200):
    db = get_db()
    cursor = db.signals.find({"symbol": symbol, "timeframe": tf}).sort("createdAt", -1).limit(limit)
    signals = []
    for item in cursor:
        item["_id"] = str(item["_id"])
        signals.append(item)
    return {"items": signals}
