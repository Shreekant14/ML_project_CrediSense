from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models import User, Applicant
from app.schemas.records import ApplicantCreate, ApplicantUpdate
from app.api.deps import get_current_user, require_roles
from app.services.audit import record_audit

router = APIRouter(prefix="/applicants", tags=["applicants"])

def _serialize(applicant: Applicant):
    return {"id": applicant.id, "user_id": applicant.user_id, "full_name": applicant.user.full_name if applicant.user else applicant.full_name, "phone": applicant.phone, "date_of_birth": applicant.date_of_birth, "employment_type": applicant.employment_type, "employment_years": applicant.employment_years, "is_archived": applicant.is_archived, "created_at": applicant.created_at, "email": applicant.user.email if applicant.user else None}

@router.get("")
def list_applicants(db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "loan_officer"))):
    rows = db.scalars(select(Applicant).where(Applicant.is_archived.is_(False)).order_by(Applicant.created_at.desc())).all()
    return [_serialize(row) for row in rows]

@router.post("", status_code=201)
def create_applicant(payload: ApplicantCreate, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "loan_officer"))):
    linked_user = None
    if payload.email:
        from sqlalchemy import func
        linked_user = db.scalar(select(User).where(func.lower(User.email) == payload.email.lower()))
        if not linked_user:
            raise HTTPException(status_code=404, detail="No registered user has this email. Create an account first or leave email blank.")
        if linked_user.applicant:
            raise HTTPException(status_code=409, detail="This user already has an applicant profile")
    row = Applicant(user_id=linked_user.id if linked_user else None, full_name=None if linked_user else payload.full_name, phone=payload.phone, date_of_birth=payload.date_of_birth, employment_type=payload.employment_type, employment_years=payload.employment_years)
    if not linked_user:
        # Standalone staff-created applicant records retain their supplied name in an unlinked user is not created.
        row.user = None
    db.add(row)
    db.flush()
    record_audit(db, user, "APPLICANT_CREATED", "applicant", row.id, f"name={payload.full_name}")
    db.commit()
    db.refresh(row)
    result = _serialize(row)
    result["full_name"] = linked_user.full_name if linked_user else payload.full_name
    return result

@router.get("/me")
def my_applicant_profile(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    row = db.scalar(select(Applicant).where(Applicant.user_id == user.id))
    if not row:
        raise HTTPException(status_code=404, detail="Applicant profile not found")
    return _serialize(row)

@router.get("/{applicant_id}")
def get_applicant(applicant_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "loan_officer"))):
    row = db.get(Applicant, applicant_id)
    if not row or row.is_archived:
        raise HTTPException(status_code=404, detail="Applicant not found")
    return _serialize(row)

@router.patch("/{applicant_id}")
def update_applicant(applicant_id: int, payload: ApplicantUpdate, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "loan_officer"))):
    row = db.get(Applicant, applicant_id)
    if not row or row.is_archived:
        raise HTTPException(status_code=404, detail="Applicant not found")
    values = payload.model_dump(exclude_unset=True)
    full_name = values.pop("full_name", None)
    for key, value in values.items():
        setattr(row, key, value)
    if full_name:
        if row.user:
            row.user.full_name = full_name
        else:
            row.full_name = full_name
    record_audit(db, user, "APPLICANT_UPDATED", "applicant", row.id)
    db.commit()
    db.refresh(row)
    return _serialize(row)

@router.post("/{applicant_id}/archive")
def archive_applicant(applicant_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "loan_officer"))):
    row = db.get(Applicant, applicant_id)
    if not row or row.is_archived:
        raise HTTPException(status_code=404, detail="Applicant not found")
    row.is_archived = True
    record_audit(db, user, "APPLICANT_ARCHIVED", "applicant", row.id)
    db.commit()
    return {"message": "Applicant archived", "applicant_id": row.id}
