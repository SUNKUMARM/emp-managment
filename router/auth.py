from fastapi import APIRouter, BackgroundTasks, Body, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from starlette.status import HTTP_201_CREATED

from schemas.auth import RefreshResponse, TokenResponse, UserCreate, UserLogin, UserResponse, LoginResponse
from service.auth import login_user, logout_user, register_user, refresh_access_token
from database import get_db
from tasks import send_welcome_email

router = APIRouter(
    prefix="/auth",
    tags=["auth"],
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=HTTP_201_CREATED
)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    try:
        return register_user(db, user_data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))



@router.post("/login", response_model=LoginResponse)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),    
    db: Session = Depends(get_db)
):
    try:
        user_data = UserLogin(
            email=form_data.username,
            password=form_data.password
        )
        tokens = login_user(db, user_data)

        return LoginResponse(**tokens)

    except ValueError:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )


@router.post("/refresh", response_model=RefreshResponse)
def refresh_token(
    refresh_token: str = Body(embed=True),
    db: Session = Depends(get_db)
):
    try:
        tokens = refresh_access_token(db, refresh_token)
        return RefreshResponse(**tokens)

    except ValueError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired refresh token"
        )


@router.post("/logout")
def logout(
    refresh_token: str = Body(embed=True),
    db: Session = Depends(get_db)
):
    try:
        logout_user(db, refresh_token)

        return {
            "message": "Logged out successfully"
        }

    except ValueError:
        raise HTTPException(
            status_code=401,
            detail="Invalid refresh token"
        )


@router.post("/test-background")
def test_background(
    background_tasks: BackgroundTasks
):
    background_tasks.add_task(
        send_welcome_email,
        "test@example.com"
    )

    return {
        "message": "Task scheduled successfully"
    }