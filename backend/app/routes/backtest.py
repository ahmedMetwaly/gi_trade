from datetime import datetime
from fastapi import APIRouter, HTTPException
from bson import ObjectId
from ..db import get_db
from ..schemas import BacktestRun

router = APIRouter(prefix="/backtest", tags=["backtest"])

@router.post("/run")
def run(payload: BacktestRun):
    db = get_db()
    result = {
        "strategyId": payload.strategyId,
        "from": payload.fromDate,
        "to": payload.toDate,
        "timeframe": payload.timeframe,
        "metrics": {
            "netProfit": 1250.5,
            "winRate": 0.58,
            "maxDD": 0.12,
            "sharpe": 1.21,
            "trades": 120,
        },
        "equityCurve": [10000, 10120, 9950, 10320],
        "createdAt": datetime.utcnow(),
    }
    insert = db.backtests.insert_one(result)
    result["_id"] = str(insert.inserted_id)
    return result

@router.get("/result")
def result(id: str):
    db = get_db()
    doc = db.backtests.find_one({"_id": ObjectId(id)})
    if not doc:
        raise HTTPException(status_code=404, detail="Result not found")
    doc["_id"] = str(doc["_id"])
    return doc
