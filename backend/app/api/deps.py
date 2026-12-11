"""Single-user local college-project mode.

Authentication is intentionally disabled in this simplified local application.
Existing User rows remain in the database because historical records reference them.
All new actions are attributed to the first active administrator account.
"""
from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models import User


def get_current_user(db: Session = Depends(get_db)) -> User:
    user = db.scalar(select(User).where(User.is_active.is_(True), User.role == "admin").order_by(User.id.asc()))
    if user is None:
        raise HTTPException(status_code=503, detail="No local workspace user exists. Check the bootstrap admin settings in .env.")
    return user


def require_roles(*roles: str):
    def checker(user: User = Depends(get_current_user)) -> User:
        # Local single-user mode: role checks are unnecessary; no public multi-user access exists.
        return user
    return checker
