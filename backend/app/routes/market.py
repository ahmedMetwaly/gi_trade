from datetime import datetime
from fastapi import APIRouter

router = APIRouter(prefix="/market", tags=["market"])

@router.get("/quote")
def quote(symbol: str):
    return {
        "symbol": symbol,
        "bid": 2345.10,
        "ask": 2345.35,
        "timestamp": datetime.utcnow(),
    }
