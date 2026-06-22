from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


# -----------------------------------------------------------------------
# Transaction Schemas
# -----------------------------------------------------------------------

class TransactionType(str, Enum):
    BUY = "buy"
    SELL = "sell"


class TransactionCreate(BaseModel):
    holding_id: int = Field(..., description="ID of the holding")
    transaction_type: TransactionType = Field(..., description="buy or sell")
    quantity: float = Field(..., gt=0, description="Amount of coin transacted")
    price_per_coin: float = Field(..., gt=0, description="Price per coin in USD at time of transaction")
    notes: Optional[str] = Field(None, max_length=500, description="Optional notes")


class TransactionResponse(BaseModel):
    id: int
    holding_id: int
    transaction_type: TransactionType
    quantity: float
    price_per_coin: float
    total_value: float
    notes: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}