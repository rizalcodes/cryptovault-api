from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Annotated

from app.database import get_db
from app.models.holding import Holding
from app.models.portfolio import Portfolio
from app.schemas.holding import HoldingCreate, HoldingUpdate, HoldingResponse
from app.utils.auth import get_current_user
from app.models.user import User

router = APIRouter(prefix="/portfolios", tags=["Holdings"])

DbDep = Annotated[Session, Depends(get_db)]
CurrentUserDep = Annotated[User, Depends(get_current_user)]


# -----------------------------------------------------------------------
# CREATE Holding
# -----------------------------------------------------------------------

@router.post("/{portfolio_id}/holdings", response_model=HoldingResponse, status_code=status.HTTP_201_CREATED)
def create_holding(portfolio_id: int, payload: HoldingCreate, db: DbDep, current_user: CurrentUserDep):
    """Add a new holding to a portfolio."""
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    holding = Holding(
    portfolio_id=portfolio_id,
    coin_id=payload.name.lower().replace(" ", "-"),
    coin_symbol=payload.symbol.upper(),
    coin_name=payload.name,
    quantity=payload.quantity,
    average_buy_price=payload.average_buy_price,
)
    
    db.add(holding)
    db.commit()
    db.refresh(holding)
    return holding


# -----------------------------------------------------------------------
# GET All Holdings
# -----------------------------------------------------------------------

@router.get("/{portfolio_id}/holdings", response_model=list[HoldingResponse])
def get_holdings(portfolio_id: int, db: DbDep, current_user: CurrentUserDep):
    """Get all holdings for a portfolio."""
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    holdings = db.query(Holding).filter(Holding.portfolio_id == portfolio_id).all()
    return holdings


# -----------------------------------------------------------------------
# GET Single Holding
# -----------------------------------------------------------------------

@router.get("/{portfolio_id}/holdings/{holding_id}", response_model=HoldingResponse)
def get_holding(portfolio_id: int, holding_id: int, db: DbDep, current_user: CurrentUserDep):
    """Get a single holding by ID."""
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    holding = db.query(Holding).filter(
        Holding.id == holding_id,
        Holding.portfolio_id == portfolio_id
    ).first()
    if not holding:
        raise HTTPException(status_code=404, detail="Holding not found")
    return holding


# -----------------------------------------------------------------------
# UPDATE Holding
# -----------------------------------------------------------------------

@router.put("/{portfolio_id}/holdings/{holding_id}", response_model=HoldingResponse)
def update_holding(portfolio_id: int, holding_id: int, payload: HoldingUpdate, db: DbDep, current_user: CurrentUserDep):
    """Update a holding by ID."""
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    holding = db.query(Holding).filter(
        Holding.id == holding_id,
        Holding.portfolio_id == portfolio_id
    ).first()
    if not holding:
        raise HTTPException(status_code=404, detail="Holding not found")
    if payload.quantity is not None:
        holding.quantity = payload.quantity
    if payload.average_buy_price is not None:
        holding.average_buy_price = payload.average_buy_price
    db.commit()
    db.refresh(holding)
    return holding


# -----------------------------------------------------------------------
# DELETE Holding
# -----------------------------------------------------------------------

@router.delete("/{portfolio_id}/holdings/{holding_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_holding(portfolio_id: int, holding_id: int, db: DbDep, current_user: CurrentUserDep):
    """Delete a holding by ID."""
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    holding = db.query(Holding).filter(
        Holding.id == holding_id,
        Holding.portfolio_id == portfolio_id
    ).first()
    if not holding:
        raise HTTPException(status_code=404, detail="Holding not found")
    db.delete(holding)
    db.commit()