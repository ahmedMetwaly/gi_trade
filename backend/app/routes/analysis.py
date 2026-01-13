from datetime import datetime
from fastapi import APIRouter

router = APIRouter(prefix="/analysis", tags=["analysis"])

@router.get("/trend")
def trend(symbol: str, tf: str):
    return {
        "symbol": symbol,
        "timeframe": tf,
        "trend": "BULLISH",
        "confidence": 0.72,
        "updatedAt": datetime.utcnow(),
    }

@router.get("/levels")
def levels(symbol: str, tf: str):
    return {
        "symbol": symbol,
        "timeframe": tf,
        "support": [2320.0, 2305.5],
        "resistance": [2358.0, 2372.4],
        "updatedAt": datetime.utcnow(),
    }
