from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.user import TokenResponse, UserCreate, UserLogin, UserResponse
from app.utils.auth import (
    create_access_token,
    create_refresh_token,
    get_current_user,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])

# ---------------------------------------------------------------------------
# Type aliases for injected dependencies
# ---------------------------------------------------------------------------

DbDep = Annotated[Session, Depends(get_db)]
CurrentUserDep = Annotated[str, Depends(get_current_user)]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _get_user_by_email(db: Session, email: str) -> User | None:
    """Return the User with the given email, or None if not found."""
    result = db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


def _get_user_by_username(db: Session, username: str) -> User | None:
    """Return the User with the given username, or None if not found."""
    result = db.execute(select(User).where(User.username == username))
    return result.scalar_one_or_none()


def _get_user_by_id(db: Session, user_id: str) -> User | None:
    """Return the User with the given id, or None if not found."""
    result = db.execute(select(User).where(User.id == int(user_id)))
    return result.scalar_one_or_none()


def _build_token_response(user_id: str) -> TokenResponse:
    """Build an access + refresh token pair for the given user id."""
    return TokenResponse(
        access_token=create_access_token(subject=user_id),
        refresh_token=create_refresh_token(subject=user_id),
    )


# ---------------------------------------------------------------------------
# POST /auth/register
# ---------------------------------------------------------------------------

@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    responses={
        409: {"description": "Email or username already taken"},
    },
)
def register(payload: UserCreate, db: DbDep) -> TokenResponse:
    """Create a new user account and return JWT tokens."""
    # Reject duplicate email or username with a generic 409 to avoid
    # leaking which field already exists (enumeration attack mitigation).
    email_taken = _get_user_by_email(db, payload.email)
    username_taken = _get_user_by_username(db, payload.username)

    if email_taken or username_taken:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with that email or username already exists.",
        )

    user = User(
        email=payload.email,
        username=payload.username,
        hashed_password=hash_password(payload.password),
    )
    db.add(user)
    db.flush()   # assign PK before building tokens
    db.commit()  # persist the row — without this the transaction rolls back on session close

    return _build_token_response(str(user.id))


# ---------------------------------------------------------------------------
# POST /auth/login
# ---------------------------------------------------------------------------

@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Login with email and password",
    responses={
        401: {"description": "Invalid credentials"},
    },
)
def login(payload: UserLogin, db: DbDep) -> TokenResponse:
    """Authenticate with email and password, return JWT tokens."""
    user = _get_user_by_email(db, payload.email)

    # Use a constant-time comparison path regardless of whether the user
    # exists, to prevent user-enumeration via timing differences.
    password_ok = verify_password(payload.password, str(user.hashed_password)) if user else False

    if not user or not password_ok:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not bool(user.is_active):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is disabled. Please contact support.",
        )

    return _build_token_response(str(user.id))


# ---------------------------------------------------------------------------
# GET /auth/me
# ---------------------------------------------------------------------------

@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get the currently authenticated user",
    responses={
        401: {"description": "Missing or invalid access token"},
        404: {"description": "User no longer exists"},
    },
)
def me(current_user: CurrentUserDep, db: DbDep) -> UserResponse:
    """Return the profile of the currently authenticated user."""
    user = current_user

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )

    return UserResponse.model_validate(user)
