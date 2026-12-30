from sqlalchemy.orm import Session
from config import settings
from models.user import User
from schemas.auth import LoginResponse, UserCreate, UserLogin
from repo.user import get_user_by_email, create_user
from security import verify_password, create_access_token, create_refresh_token, verify_refresh_token, hash_refresh_token
from datetime import datetime, timezone
from models.refresh_token import RefreshToken
import jwt

def register_user(db: Session, user_data: UserCreate):
    existing_user = get_user_by_email(db, user_data.email)

    if existing_user:
        raise ValueError("Email already registered")

    return create_user(db, user_data)

def login_user(db: Session, user_data: UserLogin):

    # 1. Find user
    user = get_user_by_email(db, user_data.email)

    if not user:
        raise ValueError("Invalid credentials")

    # 2. Verify password
    if not verify_password(
        user_data.password,
        user.hashed_password
    ):
        raise ValueError("Invalid credentials")

    # 3. Prepare token data
    token_data = {
        "sub": str(user.id),
        "role": user.role
    }

    # 4. Generate tokens
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    # 5. Decode refresh token to get expiration
    payload = jwt.decode(
        refresh_token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM]
    )

    # 6. Prepare database record
    db_token = RefreshToken(
        user_id=user.id,
        token_hash=hash_refresh_token(refresh_token),
        expires_at=datetime.fromtimestamp(
            payload["exp"],
            tz=timezone.utc
        )
    )

    # 7. Save refresh token
    try:
        db.add(db_token)
        db.commit()
    except Exception:
        db.rollback()
        raise

    # 8. Return both tokens
    return {
        "access_token": access_token,
        "refresh_token": refresh_token
    }


def refresh_access_token(db: Session, refresh_token: str):

    # 1. Verify JWT signature, expiry and token type
    user_id = verify_refresh_token(refresh_token)

    if not user_id:
        raise ValueError("Invalid refresh token")

    # 2. Find stored token hash
    token_hash = hash_refresh_token(refresh_token)

    db_token = db.query(RefreshToken).filter(
        RefreshToken.token_hash == token_hash
    ).with_for_update().first()

    if not db_token or db_token.is_revoked:
        raise ValueError("Refresh token revoked or invalid")

    # 3. Verify user
    user = db.query(User).filter(
        User.id == int(user_id)
    ).first()

    if not user or db_token.user_id != user.id:
        raise ValueError("User not found")

    # 4. Revoke old refresh token
    db_token.is_revoked = True

    # 5. Generate new tokens
    token_data = {
        "sub": str(user.id),
        "role": user.role
    }

    new_access_token = create_access_token(token_data)
    new_refresh_token = create_refresh_token(token_data)

    # 6. Decode new refresh token to obtain expiry
    payload = jwt.decode(
        new_refresh_token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM]
    )

    # 7. Store new refresh token hash
    new_db_token = RefreshToken(
        user_id=user.id,
        token_hash=hash_refresh_token(new_refresh_token),
        expires_at=datetime.fromtimestamp(
            payload["exp"],
            tz=timezone.utc
        ),
        is_revoked=False
    )

    db.add(new_db_token)

    # 8. Save old revocation + new token together
    db.commit()

    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token
    }


def logout_user(db: Session, refresh_token: str):

    # 1. Validate refresh token
    user_id = verify_refresh_token(refresh_token)

    if not user_id:
        raise ValueError("Invalid refresh token")

    # 2. Find refresh token in database
    token_hash = hash_refresh_token(refresh_token)

    db_token = db.query(RefreshToken).filter(
        RefreshToken.token_hash == token_hash,
        RefreshToken.user_id == int(user_id)
    ).with_for_update().first()

    if not db_token:
        raise ValueError("Refresh token not found")

    # 3. Revoke token
    if not db_token.is_revoked:
        db_token.is_revoked = True
        db.commit()

    return True