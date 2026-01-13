from fastapi import FastAPI
from .routes import auth, market, analysis, signals, bot, orders, backtest
from .websocket import router as ws_router

app = FastAPI(title="Gold AI Trade API")

app.include_router(auth.router)
app.include_router(market.router)
app.include_router(analysis.router)
app.include_router(signals.router)
app.include_router(bot.router)
app.include_router(orders.router)
app.include_router(backtest.router)
app.include_router(ws_router)
