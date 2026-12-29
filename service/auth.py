from sqlalchemy.orm import Session
from models.user import User
from schemas.auth import LoginResponse, UserCreate, UserLogin
from repo.user import get_user_by_email, create_user
from security import verify_password, create_access_token, create_refresh_token, verify_refresh_token


def register_user(db: Session, user_data: UserCreate):
    existing_user = get_user_by_email(db, user_data.email)

    if existing_user:
        raise ValueError("Email already registered")

    return create_user(db, user_data)


def login_user(db: Session, user_data: UserLogin):

    user = get_user_by_email(db, user_data.email)

    if not user:
        raise ValueError("Invalid credentials")

    if not verify_password(
        user_data.password, 
        user.hashed_password
    ):
        raise ValueError("Invalid credentials")

    access_token = create_access_token({
        "sub": str(user.id),
        "role": user.role
    })
    refresh_token = create_refresh_token({
        "sub": str(user.id),
        "role": user.role
    })

    return {
        "access_token": access_token,
        "refresh_token": refresh_token
    }


def refresh_access_token(db: Session, refresh_token: str):

    user_id = verify_refresh_token(refresh_token)

    if not user_id:
        raise ValueError("Invalid refresh token")

    user = db.query(User).filter(
        User.id == int(user_id)
    ).first()

    if not user:
        raise ValueError("User not found")

    token_data = {
        "sub": str(user.id),
        "role": user.role
    }

    return create_access_token(token_data)