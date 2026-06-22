from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Annotated

from app.database import get_db
from app.models.portfolio import Portfolio
from app.schemas.portfolio import PortfolioCreate, PortfolioUpdate, PortfolioResponse
from app.utils.auth import get_current_user
from app.models.user import User

router = APIRouter(prefix="/portfolios", tags=["Portfolios"])

DbDep = Annotated[Session, Depends(get_db)]
CurrentUserDep = Annotated[User, Depends(get_current_user)]


# -----------------------------------------------------------------------
# CREATE Portfolio
# -----------------------------------------------------------------------

@router.post("/", response_model=PortfolioResponse, status_code=status.HTTP_201_CREATED)
def create_portfolio(payload: PortfolioCreate, db: DbDep, current_user: CurrentUserDep):
    """Create a new portfolio for the current user."""
    portfolio = Portfolio(
        user_id=current_user.id,
        name=payload.name,
        description=payload.description,
    )
    db.add(portfolio)
    db.commit()
    db.refresh(portfolio)
    return portfolio


# -----------------------------------------------------------------------
# GET All Portfolios
# -----------------------------------------------------------------------

@router.get("/", response_model=list[PortfolioResponse])
def get_portfolios(db: DbDep, current_user: CurrentUserDep):
    """Get all portfolios for the current user."""
    portfolios = db.query(Portfolio).filter(Portfolio.user_id == current_user.id).all()
    return portfolios


# -----------------------------------------------------------------------
# GET Single Portfolio
# -----------------------------------------------------------------------

@router.get("/{portfolio_id}", response_model=PortfolioResponse)
def get_portfolio(portfolio_id: int, db: DbDep, current_user: CurrentUserDep):
    """Get a single portfolio by ID."""
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    return portfolio


# -----------------------------------------------------------------------
# UPDATE Portfolio
# -----------------------------------------------------------------------

@router.put("/{portfolio_id}", response_model=PortfolioResponse)
def update_portfolio(portfolio_id: int, payload: PortfolioUpdate, db: DbDep, current_user: CurrentUserDep):
    """Update a portfolio by ID."""
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    if payload.name is not None:
        portfolio.name = payload.name
    if payload.description is not None:
        portfolio.description = payload.description
    db.commit()
    db.refresh(portfolio)
    return portfolio


# -----------------------------------------------------------------------
# DELETE Portfolio
# -----------------------------------------------------------------------

@router.delete("/{portfolio_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_portfolio(portfolio_id: int, db: DbDep, current_user: CurrentUserDep):
    """Delete a portfolio by ID."""
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    db.delete(portfolio)
    db.commit()