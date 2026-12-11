from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr, Field
from app.database.session import get_db
from app.models import User
from app.schemas.auth import UserOut
from app.api.deps import require_roles
from app.core.security import hash_password
from app.services.audit import record_audit

router = APIRouter(prefix="/users", tags=["user administration"])

class UserCreateByAdmin(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)
    role: str

class UserStatusUpdate(BaseModel):
    is_active: bool

@router.get("", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db), admin: User = Depends(require_roles("admin"))):
    return db.scalars(select(User).order_by(User.created_at.desc())).all()

@router.post("", response_model=UserOut, status_code=201)
def create_user(payload: UserCreateByAdmin, db: Session = Depends(get_db), admin: User = Depends(require_roles("admin"))):
    role = payload.role.lower()
    if role not in {"admin", "loan_officer", "applicant"}:
        raise HTTPException(status_code=422, detail="Role must be admin, loan_officer or applicant")
    email = payload.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="Email already exists")
    user = User(full_name=payload.full_name.strip(), email=email, password_hash=hash_password(payload.password), role=role)
    db.add(user)
    db.flush()
    if role == "applicant":
        from app.models import Applicant
        db.add(Applicant(user_id=user.id))
    record_audit(db, admin, "USER_CREATED", "user", user.id, f"role={role}")
    db.commit()
    db.refresh(user)
    return user

@router.patch("/{user_id}/status", response_model=UserOut)
def update_user_status(user_id: int, payload: UserStatusUpdate, db: Session = Depends(get_db), admin: User = Depends(require_roles("admin"))):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == admin.id and not payload.is_active:
        raise HTTPException(status_code=400, detail="You cannot deactivate your own account")
    user.is_active = payload.is_active
    record_audit(db, admin, "USER_STATUS_UPDATED", "user", user.id, f"is_active={user.is_active}")
    db.commit()
    db.refresh(user)
    return user
