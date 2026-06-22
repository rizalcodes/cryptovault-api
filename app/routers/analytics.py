from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Annotated
from pydantic import BaseModel
import requests

from app.database import get_db
from app.models.portfolio import Portfolio
from app.models.holding import Holding
from app.models.transaction import Transaction
from app.utils.auth import get_current_user
from app.models.user import User

router = APIRouter(prefix="/analytics", tags=["Analytics"])

DbDep = Annotated[Session, Depends(get_db)]
CurrentUserDep = Annotated[User, Depends(get_current_user)]

COINGECKO_BASE_URL = "https://api.coingecko.com/api/v3"


# -----------------------------------------------------------------------
# Response Schemas
# -----------------------------------------------------------------------

class HoldingAnalytics(BaseModel):
    coin_id: str
    coin_symbol: str
    coin_name: str
    quantity: float
    average_buy_price: float
    current_price: float
    total_invested: float
    current_value: float
    pnl: float
    pnl_percentage: float


class PortfolioAnalytics(BaseModel):
    portfolio_id: int
    portfolio_name: str
    total_invested: float
    current_value: float
    total_pnl: float
    total_pnl_percentage: float
    holdings: list[HoldingAnalytics]


# -----------------------------------------------------------------------
# GET Portfolio Analytics
# -----------------------------------------------------------------------

@router.get("/{portfolio_id}", response_model=PortfolioAnalytics)
def get_portfolio_analytics(portfolio_id: int, db: DbDep, current_user: CurrentUserDep):
    """Get full analytics for a portfolio including PnL for each holding."""
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")

    holdings = db.query(Holding).filter(Holding.portfolio_id == portfolio_id).all()
    if not holdings:
        return PortfolioAnalytics(
            portfolio_id=portfolio.id,
            portfolio_name=portfolio.name,
            total_invested=0,
            current_value=0,
            total_pnl=0,
            total_pnl_percentage=0,
            holdings=[],
        )

    # Fetch live prices from CoinGecko
    coin_ids = ",".join([h.coin_id for h in holdings])
    url = f"{COINGECKO_BASE_URL}/coins/markets"
    params = {
        "vs_currency": "usd",
        "ids": coin_ids,
        "sparkline": False,
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        price_data = {coin["id"]: coin["current_price"] for coin in response.json()}
    except Exception:
        raise HTTPException(status_code=502, detail="Failed to fetch live prices from CoinGecko")

    holdings_analytics = []
    total_invested = 0
    current_value = 0

    for holding in holdings:
        current_price = price_data.get(holding.coin_id, 0)
        total_inv = holding.quantity * holding.average_buy_price
        curr_val = holding.quantity * current_price
        pnl = curr_val - total_inv
        pnl_pct = (pnl / total_inv * 100) if total_inv > 0 else 0

        total_invested += total_inv
        current_value += curr_val

        holdings_analytics.append(HoldingAnalytics(
            coin_id=holding.coin_id,
            coin_symbol=holding.coin_symbol,
            coin_name=holding.coin_name,
            quantity=holding.quantity,
            average_buy_price=holding.average_buy_price,
            current_price=current_price,
            total_invested=total_inv,
            current_value=curr_val,
            pnl=pnl,
            pnl_percentage=pnl_pct,
        ))

    total_pnl = current_value - total_invested
    total_pnl_pct = (total_pnl / total_invested * 100) if total_invested > 0 else 0

    return PortfolioAnalytics(
        portfolio_id=portfolio.id,
        portfolio_name=portfolio.name,
        total_invested=total_invested,
        current_value=current_value,
        total_pnl=total_pnl,
        total_pnl_percentage=total_pnl_pct,
        holdings=holdings_analytics,
    )