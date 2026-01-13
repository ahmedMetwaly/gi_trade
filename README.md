# Gold AI Trade MVP (MT5 + Demo + MongoDB)

هذا المستند يلخّص المعمارية المقترحة وتخطيط الـ MVP لمنتج تداول XAUUSD
باستخدام Flutter + FastAPI + MongoDB + MT5 Executor مع وضع تجريبي (Demo) أولًا.

## المعمارية النهائية

- **Flutter App**: عرض البيانات + إعدادات البوت + تشارت + تنبيهات.
- **Backend (FastAPI)**:
  - يجمع بيانات XAUUSD
  - يشغّل الـ AI / القواعد
  - يعمل Backtesting
  - يدير المخاطر
  - يرسل أوامر للتنفيذ
- **Trade Executor Service (Python + MT5)** على **VPS/Server**:
  - الوحيد الذي يحتفظ ببيانات الدخول للـ MT5
  - ينفّذ أوامر Buy/Sell/Close
- **MongoDB**: تخزين المستخدمين + الإشارات + الصفقات + إعدادات الاستراتيجيات + نتائج الباك تيست.

> ملاحظة أمنية: لا يتم تخزين بيانات دخول MT5 داخل Flutter نهائيًا، بل في الـ Executor فقط.

---

## 1) نماذج البيانات (MongoDB Collections)

### `users`

- `_id`, `email`, `passwordHash`, `createdAt`

### `strategies`

- `_id`, `name`, `timeframes`, `rules`, `aiModel`, `isActive`

### `signals`

- `_id`, `symbol: "XAUUSD"`, `timeframe: "H1"`,
  `action: BUY|SELL|HOLD`, `entry`, `sl`, `tp1`, `tp2`,
  `confidence`, `reasons[]`, `createdAt`, `strategyId`

### `bot_settings`

- `_id`, `userId`, `riskPerTrade` (مثلاً 0.01), `maxDailyLoss`, `maxTradesPerDay`,
  `timeWindow`, `enabled`, `strategyId`, `mode: DEMO`

### `trade_orders`

- `_id`, `userId`, `symbol`, `action`, `volume`, `entry`, `sl`, `tp`,
  `status: PENDING|SENT|FILLED|REJECTED|CLOSED`,
  `mt5Ticket`, `requestedAt`, `filledAt`, `closedAt`, `pnl`

### `backtests`

- `_id`, `strategyId`, `from`, `to`, `timeframe`,
  `metrics: { netProfit, winRate, maxDD, sharpe, trades }`,
  `equityCurve[]`, `createdAt`

---

## 2) API Endpoints (FastAPI)

### Auth

- `POST /auth/register`
- `POST /auth/login` → يرجّع `accessToken + refreshToken`
- `POST /auth/refresh`

### Market Data + Analysis

- `GET /market/quote?symbol=XAUUSD`
- `GET /analysis/trend?symbol=XAUUSD&tf=H1`
- `GET /analysis/levels?symbol=XAUUSD&tf=H1` (support/resistance)

### Signals

- `GET /signals/latest?symbol=XAUUSD&tf=H1`
- `GET /signals/history?symbol=XAUUSD&tf=H1&limit=200`

### Bot Control

- `GET /bot/settings`
- `POST /bot/settings` (تحديث إعدادات المخاطر)
- `POST /bot/enable`
- `POST /bot/disable`

### Orders / Trades

- `POST /orders/place` (يدخل queue للتنفيذ)
- `POST /orders/close`
- `GET /orders/open`
- `GET /orders/history?limit=200`

### Backtesting

- `POST /backtest/run`
- `GET /backtest/result?id=...`

### Realtime

- `WS /ws/stream` (signals + orders updates)

---

## 3) Queue بين الـ Backend والـ Executor

- الـ Backend يكتب `trade_orders` بحالة `PENDING`.
- الـ Executor يعمل Polling كل 1-2 ثانية أو يستخدم Redis Queue.
- ينفّذ في MT5.
- يرجّع النتيجة ويحدّث `status + mt5Ticket`.

---

## 4) تنفيذ MT5 Executor (Python) — نموذج مبسط

> مثال مختصر للتنفيذ على VPS فيه MT5.

```python
import time
import MetaTrader5 as mt5
from pymongo import MongoClient
from datetime import datetime

MONGO = MongoClient("mongodb://localhost:27017")
db = MONGO["gold_ai"]

def ensure_mt5():
    if not mt5.initialize():
        raise RuntimeError("MT5 init failed", mt5.last_error())

def place_order(order):
    symbol = order["symbol"]
    action = order["action"]  # BUY/SELL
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
                    {"$set": {
                        "status": "FILLED",
                        "mt5Ticket": res["ticket"],
                        "filledAt": datetime.utcnow(),
                        "entry": res["price"]
                    }}
                )
            else:
                db.trade_orders.update_one(
                    {"_id": order["_id"]},
                    {"$set": {"status": "REJECTED", "error": res["error"]}}
                )
        time.sleep(2)

if __name__ == "__main__":
    loop()
```

---

## 5) Risk Engine (حساب حجم الصفقة)

- مخاطرة 1% من رأس المال لكل صفقة.
- حجم اللوت يعتمد على `StopLoss distance`.

معادلة تقريبية:

- `riskAmount = balance * riskPerTrade`
- `lot = riskAmount / (SL_points * pointValue)`

الـ Backend يحسبها ويرسل `volume` للـ Executor.

---

## 6) هيكل Flutter (BLoC)

### Pages

- `DashboardPage`
- `SignalsPage`
- `AutoTradePage`
- `InvestLongTermPage`
- `BacktestPage`

### Core

- `data/` (models + dto)
- `domain/` (usecases)
- `presentation/` (bloc + ui)
- `services/` (api client + websocket + notifications)

### BLoCs

- `AuthBloc`
- `MarketBloc` (quote + trend + levels)
- `SignalsBloc`
- `BotBloc` (settings + enable/disable + status)
- `OrdersBloc`
- `BacktestBloc`
- `InvestBloc` (DCA plan + long-term signals)

---

## 7) Realtime داخل Flutter

WebSocket يستقبل:

- `signal_created`
- `order_status_changed`
- `bot_status`

وبالتالي UI يحدث فورًا بدون refresh.

---

## 8) الواجهات الأساسية داخل التطبيق

- **Analysis**: Trend + Confidence + Levels
- **Signals**: Entry/SL/TP + Reasons + Win rate تاريخي
- **Auto Trade**: Enable/Disable + إدارة مخاطر + سجل تنفيذ + Kill Switch
- **Long-term**: DCA + مناطق تجميع + اتجاه أسبوعي/شهري + تنبيهات

---

## 9) Kill Switch

في الـ Backend:

- لو `dailyPnL <= -maxDailyLoss` → `bot.enabled = false` + إغلاق أو منع صفقات جديدة.
- لو `maxTradesPerDay` اتعدى → وقف.

---

## الخطوة التالية: MVP من 7 موديولات

1. Login + JWT
2. Dashboard (Trend + Quote)
3. Signals (List + Details)
4. Bot Settings + Enable/Disable
5. Orders (Open/History)
6. WebSocket updates
7. Executor Demo على VPS
