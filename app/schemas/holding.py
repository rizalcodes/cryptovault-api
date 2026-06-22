from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional


# -----------------------------------------------------------------------
# Holding Schemas
# -----------------------------------------------------------------------

class HoldingCreate(BaseModel):
    symbol: str = Field(..., min_length=1, max_length=20, description="Coin symbol e.g. BTC")
    name: str = Field(..., min_length=1, max_length=100, description="Coin name e.g. Bitcoin")
    quantity: float = Field(..., gt=0, description="Amount of coin held")
    average_buy_price: float = Field(..., gt=0, description="Average buy price in USD")


class HoldingUpdate(BaseModel):
    quantity: Optional[float] = Field(None, gt=0)
    average_buy_price: Optional[float] = Field(None, gt=0)


class HoldingResponse(BaseModel):
    id: int
    portfolio_id: int
    coin_id: str
    coin_symbol: str
    coin_name: str
    quantity: float
    average_buy_price: float
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}