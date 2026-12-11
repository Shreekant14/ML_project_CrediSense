from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
from app.database.session import get_db
from app.models import User, Applicant, LoanApplication
from app.schemas.records import ApplicationCreate, ApplicationStatusUpdate
from app.api.deps import get_current_user, require_roles
from app.services.audit import record_audit

router = APIRouter(prefix="/applications", tags=["loan applications"])
VALID_STATUSES = {"DRAFT", "SUBMITTED", "UNDER_REVIEW", "REQUIRES_INFORMATION", "COMPLETED", "WITHDRAWN", "ARCHIVED"}

@router.post("", status_code=201)
def create_application(payload: ApplicationCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    applicant = db.get(Applicant, payload.applicant_id)
    if not applicant or applicant.is_archived:
        raise HTTPException(status_code=404, detail="Applicant not found")
    if user.role == "applicant" and applicant.user_id != user.id:
        raise HTTPException(status_code=403, detail="Applicants can only submit applications for their own profile")
    if user.role not in {"admin", "loan_officer", "applicant"}:
        raise HTTPException(status_code=403, detail="Not permitted")
    row = LoanApplication(**payload.model_dump(), status="SUBMITTED")
    db.add(row)
    db.flush()
    record_audit(db, user, "APPLICATION_CREATED", "loan_application", row.id)
    db.commit()
    db.refresh(row)
    return row

@router.get("")
def list_applications(status_filter: str | None = Query(default=None, alias="status"), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    stmt = select(LoanApplication).order_by(LoanApplication.created_at.desc())
    if user.role == "applicant":
        applicant = db.scalar(select(Applicant).where(Applicant.user_id == user.id))
        if not applicant:
            return []
        stmt = stmt.where(LoanApplication.applicant_id == applicant.id)
    if status_filter:
        stmt = stmt.where(LoanApplication.status == status_filter.upper())
    return db.scalars(stmt).all()

@router.get("/{application_id}")
def get_application(application_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    row = db.get(LoanApplication, application_id)
    if not row:
        raise HTTPException(status_code=404, detail="Application not found")
    if user.role == "applicant":
        applicant = db.scalar(select(Applicant).where(Applicant.user_id == user.id))
        if not applicant or row.applicant_id != applicant.id:
            raise HTTPException(status_code=403, detail="Not permitted")
    return row

@router.patch("/{application_id}/status")
def update_application_status(application_id: int, payload: ApplicationStatusUpdate, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "loan_officer"))):
    row = db.get(LoanApplication, application_id)
    if not row:
        raise HTTPException(status_code=404, detail="Application not found")
    status_value = payload.status.upper()
    if status_value not in VALID_STATUSES:
        raise HTTPException(status_code=422, detail=f"Status must be one of: {', '.join(sorted(VALID_STATUSES))}")
    previous = row.status
    row.status = status_value
    row.notes = payload.notes if payload.notes is not None else row.notes
    record_audit(db, user, "APPLICATION_STATUS_UPDATED", "loan_application", row.id, f"{previous}->{status_value}")
    db.commit()
    db.refresh(row)
    return row

@router.post("/{application_id}/archive")
def archive_application(application_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "loan_officer"))):
    row = db.get(LoanApplication, application_id)
    if not row:
        raise HTTPException(status_code=404, detail="Application not found")
    row.status = "ARCHIVED"
    record_audit(db, user, "APPLICATION_ARCHIVED", "loan_application", row.id)
    db.commit()
    return {"message": "Application archived", "application_id": row.id}
