"""
Transaction model for CryptoVault API.
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base


class TransactionType(str, enum.Enum):
    """Enum for transaction types."""
    BUY = "buy"
    SELL = "sell"
    TRANSFER_IN = "transfer_in"
    TRANSFER_OUT = "transfer_out"


class Transaction(Base):
    """Transaction model representing buy/sell/transfer history."""

    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    coin_id = Column(String, nullable=False)
    coin_symbol = Column(String, nullable=False)
    coin_name = Column(String, nullable=False)
    transaction_type = Column(Enum(TransactionType), nullable=False)
    quantity = Column(Float, nullable=False)
    price_per_coin = Column(Float, nullable=False)
    total_value = Column(Float, nullable=False)
    notes = Column(String, nullable=True)
    portfolio_id = Column(Integer, ForeignKey("portfolios.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    portfolio = relationship("Portfolio", back_populates="transactions")