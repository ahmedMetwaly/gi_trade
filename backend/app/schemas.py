from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: str = Field(alias="_id")
    email: EmailStr
    createdAt: datetime

class TokenPair(BaseModel):
    accessToken: str
    refreshToken: str

class Strategy(BaseModel):
    id: str = Field(alias="_id")
    name: str
    timeframes: List[str]
    rules: List[str]
    aiModel: Optional[str] = None
    isActive: bool

class Signal(BaseModel):
    id: str = Field(alias="_id")
    symbol: str
    timeframe: str
    action: str
    entry: float
    sl: float
    tp1: float
    tp2: Optional[float] = None
    confidence: float
    reasons: List[str]
    createdAt: datetime
    strategyId: Optional[str] = None

class BotSettings(BaseModel):
    id: str = Field(alias="_id")
    userId: str
    riskPerTrade: float
    maxDailyLoss: float
    maxTradesPerDay: int
    timeWindow: str
    enabled: bool
    strategyId: Optional[str] = None
    mode: str

class TradeOrder(BaseModel):
    id: str = Field(alias="_id")
    userId: str
    symbol: str
    action: str
    volume: float
    entry: Optional[float] = None
    sl: float
    tp: float
    status: str
    mt5Ticket: Optional[str] = None
    requestedAt: datetime
    filledAt: Optional[datetime] = None
    closedAt: Optional[datetime] = None
    pnl: Optional[float] = None

class TradeOrderCreate(BaseModel):
    symbol: str
    action: str
    volume: float
    entry: Optional[float] = None
    sl: float
    tp: float

class TradeOrderClose(BaseModel):
    orderId: str

class BacktestRun(BaseModel):
    strategyId: str
    fromDate: datetime
    toDate: datetime
    timeframe: str

class BacktestResult(BaseModel):
    id: str = Field(alias="_id")
    strategyId: str
    fromDate: datetime
    toDate: datetime
    timeframe: str
    metrics: dict
    equityCurve: List[float]
    createdAt: datetime
