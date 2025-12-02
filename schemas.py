from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional


class OHLCVCreate(BaseModel):
    datetime: datetime
    open: float = Field(gt=0)
    high: float = Field(gt=0)
    low: float = Field(gt=0)
    close: float = Field(gt=0)
    volume: int = Field(ge=0)
    
    @field_validator('high')
    @classmethod
    def validate_high(cls, v, info):
        if 'low' in info.data and v < info.data['low']:
            raise ValueError('high must be >= low')
        if 'open' in info.data and v < info.data['open']:
            raise ValueError('high must be >= open')
        if 'close' in info.data and v < info.data['close']:
            raise ValueError('high must be >= close')
        return v
    
    @field_validator('low')
    @classmethod
    def validate_low(cls, v, info):
        if 'open' in info.data and v > info.data['open']:
            raise ValueError('low must be <= open')
        if 'close' in info.data and v > info.data['close']:
            raise ValueError('low must be <= close')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "datetime": "2024-01-01T09:15:00",
                "open": 500.50,
                "high": 510.75,
                "low": 495.25,
                "close": 505.00,
                "volume": 1000000
            }
        }


class OHLCVResponse(BaseModel):
    id: int
    datetime: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    
    class Config:
        from_attributes = True


class StrategyPerformance(BaseModel):
    strategy_name: str
    short_ma_period: int
    long_ma_period: int
    total_signals: int
    buy_signals: int
    sell_signals: int
    total_return_percent: float
    total_trades: int
    profitable_trades: int
    win_rate_percent: float
    max_drawdown_percent: Optional[float] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "strategy_name": "Moving Average Crossover",
                "short_ma_period": 20,
                "long_ma_period": 50,
                "total_signals": 15,
                "buy_signals": 8,
                "sell_signals": 7,
                "total_return_percent": 12.5,
                "total_trades": 7,
                "profitable_trades": 5,
                "win_rate_percent": 71.43,
                "max_drawdown_percent": -5.2
            }
        }
