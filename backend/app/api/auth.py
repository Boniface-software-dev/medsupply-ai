from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.security import create_access_token, verify_password_constant_time
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import TokenOut, UserOut
from app.services import audit_service

router = APIRouter(tags=["auth"])


@router.post("/auth/login", response_model=TokenOut)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)) -> TokenOut:
    email = form.username.strip().lower()
    user = db.scalar(select(User).where(User.email == email))
    password_ok = verify_password_constant_time(form.password, user.hashed_password if user else None)

    if user is None or not user.is_active or not password_ok:
        audit_service.record(
            db,
            actor_id=user.id if user else None,
            action="auth.login_failed",
            entity="user",
            entity_id=str(user.id) if user else "unknown",
        )
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    audit_service.record(
        db, actor_id=user.id, action="auth.login_succeeded", entity="user", entity_id=str(user.id)
    )
    db.commit()
    return TokenOut(access_token=create_access_token(user.id))


@router.get("/auth/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)) -> User:
    return user
