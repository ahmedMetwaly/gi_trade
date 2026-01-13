import time
from datetime import datetime

from pymongo import MongoClient

try:
    import MetaTrader5 as mt5
except ImportError:
    mt5 = None

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "gold_ai"

client = MongoClient(MONGO_URI)
db = client[DB_NAME]


def ensure_mt5():
    if mt5 is None:
        raise RuntimeError("MetaTrader5 package is not installed")
    if not mt5.initialize():
        raise RuntimeError("MT5 init failed", mt5.last_error())


def place_order(order):
    symbol = order["symbol"]
    action = order["action"]
    volume = float(order["volume"])
    sl = float(order["sl"])
    tp = float(order["tp"])

    if not mt5.symbol_select(symbol, True):
        return {"ok": False, "error": f"symbol_select failed: {symbol}"}

    tick = mt5.symbol_info_tick(symbol)
    price = tick.ask if action == "BUY" else tick.bid
    order_type = mt5.ORDER_TYPE_BUY if action == "BUY" else mt5.ORDER_TYPE_SELL

    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": volume,
        "type": order_type,
        "price": price,
        "sl": sl,
        "tp": tp,
        "deviation": 20,
        "magic": 20260113,
        "comment": "GoldAI Demo",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_FOK,
    }

    result = mt5.order_send(request)
    if result is None:
        return {"ok": False, "error": str(mt5.last_error())}
    if result.retcode != mt5.TRADE_RETCODE_DONE:
        return {"ok": False, "error": f"retcode={result.retcode}", "raw": result._asdict()}

    return {"ok": True, "ticket": result.order, "price": price}


def loop():
    ensure_mt5()
    while True:
        pending = list(db.trade_orders.find({"status": "PENDING"}).sort("requestedAt", 1).limit(5))
        for order in pending:
            res = place_order(order)
            if res["ok"]:
                db.trade_orders.update_one(
                    {"_id": order["_id"]},
                    {
                        "$set": {
                            "status": "FILLED",
                            "mt5Ticket": res["ticket"],
                            "filledAt": datetime.utcnow(),
                            "entry": res["price"],
                        }
                    },
                )
            else:
                db.trade_orders.update_one(
                    {"_id": order["_id"]},
                    {"$set": {"status": "REJECTED", "error": res["error"]}},
                )
        time.sleep(2)


if __name__ == "__main__":
    loop()
