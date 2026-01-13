from dataclasses import dataclass

@dataclass
class RiskInput:
    balance: float
    risk_per_trade: float
    sl_points: float
    point_value: float


def calculate_lot_size(data: RiskInput) -> float:
    if data.sl_points <= 0 or data.point_value <= 0:
        raise ValueError("SL points and point value must be > 0")
    risk_amount = data.balance * data.risk_per_trade
    return round(risk_amount / (data.sl_points * data.point_value), 2)
