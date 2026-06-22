from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Annotated

from app.database import get_db
from app.models.transaction import Transaction
from app.models.holding import Holding
from app.models.portfolio import Portfolio
from app.schemas.transaction import TransactionCreate, TransactionResponse
from app.utils.auth import get_current_user
from app.models.user import User

router = APIRouter(prefix="/transactions", tags=["Transactions"])

DbDep = Annotated[Session, Depends(get_db)]
CurrentUserDep = Annotated[User, Depends(get_current_user)]


# -----------------------------------------------------------------------
# CREATE Transaction
# -----------------------------------------------------------------------

@router.post("/", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
def create_transaction(payload: TransactionCreate, db: DbDep, current_user: CurrentUserDep):
    """Log a new buy/sell transaction."""
    holding = db.query(Holding).join(Portfolio).filter(
        Holding.id == payload.holding_id,
        Portfolio.user_id == current_user.id
    ).first()
    if not holding:
        raise HTTPException(status_code=404, detail="Holding not found")
    total_value = payload.quantity * payload.price_per_coin
    transaction = Transaction(
        holding_id=payload.holding_id,
        portfolio_id=holding.portfolio_id,
        coin_id=holding.coin_id,
        coin_symbol=holding.coin_symbol,
        coin_name=holding.coin_name,
        transaction_type=payload.transaction_type,
        quantity=payload.quantity,
        price_per_coin=payload.price_per_coin,
        total_value=total_value,
        notes=payload.notes,
    )
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return transaction


# -----------------------------------------------------------------------
# GET All Transactions
# -----------------------------------------------------------------------

@router.get("/", response_model=list[TransactionResponse])
def get_transactions(db: DbDep, current_user: CurrentUserDep):
    """Get all transactions for the current user."""
    transactions = db.query(Transaction).join(Portfolio).filter(
        Portfolio.user_id == current_user.id
    ).all()
    return transactions


# -----------------------------------------------------------------------
# GET Transactions by Holding
# -----------------------------------------------------------------------

@router.get("/holding/{holding_id}", response_model=list[TransactionResponse])
def get_transactions_by_holding(holding_id: int, db: DbDep, current_user: CurrentUserDep):
    """Get all transactions for a specific holding."""
    holding = db.query(Holding).join(Portfolio).filter(
        Holding.id == holding_id,
        Portfolio.user_id == current_user.id
    ).first()
    if not holding:
        raise HTTPException(status_code=404, detail="Holding not found")
    transactions = db.query(Transaction).filter(
        Transaction.holding_id == holding_id
    ).all()
    return transactions


# -----------------------------------------------------------------------
# GET Single Transaction
# -----------------------------------------------------------------------

@router.get("/{transaction_id}", response_model=TransactionResponse)
def get_transaction(transaction_id: int, db: DbDep, current_user: CurrentUserDep):
    """Get a single transaction by ID."""
    transaction = db.query(Transaction).join(Portfolio).filter(
        Transaction.id == transaction_id,
        Portfolio.user_id == current_user.id
    ).first()
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transaction


# -----------------------------------------------------------------------
# DELETE Transaction
# -----------------------------------------------------------------------

@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(transaction_id: int, db: DbDep, current_user: CurrentUserDep):
    """Delete a transaction by ID."""
    transaction = db.query(Transaction).join(Portfolio).filter(
        Transaction.id == transaction_id,
        Portfolio.user_id == current_user.id
    ).first()
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    db.delete(transaction)
    db.commit()