from datetime import datetime
from fastapi import APIRouter
from ..db import get_db

router = APIRouter(prefix="/bot", tags=["bot"])

@router.get("/settings")
def get_settings(userId: str):
    db = get_db()
    settings = db.bot_settings.find_one({"userId": userId})
    if not settings:
        settings = {
            "userId": userId,
            "riskPerTrade": 0.01,
            "maxDailyLoss": 200.0,
            "maxTradesPerDay": 5,
            "timeWindow": "08:00-20:00",
            "enabled": False,
            "strategyId": None,
            "mode": "DEMO",
            "createdAt": datetime.utcnow(),
        }
        result = db.bot_settings.insert_one(settings)
        settings["_id"] = str(result.inserted_id)
    else:
        settings["_id"] = str(settings["_id"])
    return settings

@router.post("/settings")
def update_settings(payload: dict):
    db = get_db()
    user_id = payload.get("userId")
    db.bot_settings.update_one({"userId": user_id}, {"$set": payload}, upsert=True)
    return {"ok": True}

@router.post("/enable")
def enable(userId: str):
    db = get_db()
    db.bot_settings.update_one({"userId": userId}, {"$set": {"enabled": True}})
    return {"ok": True}

@router.post("/disable")
def disable(userId: str):
    db = get_db()
    db.bot_settings.update_one({"userId": userId}, {"$set": {"enabled": False}})
    return {"ok": True}
