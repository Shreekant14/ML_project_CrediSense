from collections import Counter
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.api.deps import get_current_user
from app.models import User, LoanApplication, Applicant, PredictionRecord

router = APIRouter(prefix="/analytics", tags=["analytics"])


def _application_scope(user: User, db: Session):
    stmt = select(LoanApplication)
    if user.role == "applicant":
        applicant = db.scalar(select(Applicant).where(Applicant.user_id == user.id))
        if not applicant:
            return stmt.where(LoanApplication.id == -1)
        stmt = stmt.where(LoanApplication.applicant_id == applicant.id)
    return stmt


@router.get("/dashboard")
def dashboard_analytics(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    applications = db.scalars(_application_scope(user, db)).all()
    app_ids = [a.id for a in applications]
    prediction_stmt = select(PredictionRecord)
    if user.role == "applicant":
        prediction_stmt = prediction_stmt.where(PredictionRecord.requested_by == user.id)
    predictions = db.scalars(prediction_stmt.order_by(PredictionRecord.created_at.desc())).all()
    linked_predictions = [p for p in predictions if p.application_id in app_ids] if user.role == "applicant" else predictions
    statuses = Counter(a.status for a in applications)
    risk_counts = {"low": 0, "medium": 0, "high": 0}
    for prediction in linked_predictions:
        probability = prediction.distress_probability
        risk_counts["high" if probability >= .5 else "medium" if probability >= .2 else "low"] += 1
    average = (sum(p.distress_probability for p in linked_predictions) / len(linked_predictions)) if linked_predictions else None
    return {
        "total_applications": len(applications),
        "pending_review": sum(count for status, count in statuses.items() if status in {"SUBMITTED", "UNDER_REVIEW", "REQUIRES_INFORMATION"}),
        "completed_applications": statuses.get("COMPLETED", 0),
        "withdrawn_applications": statuses.get("WITHDRAWN", 0),
        "total_predictions": len(linked_predictions),
        "high_risk_predictions": risk_counts["high"],
        "average_distress_probability": average,
        "risk_distribution": risk_counts,
        "status_distribution": dict(statuses),
        "notice": "Risk bands are descriptive groupings of the dataset's financial-distress estimate, not lending decisions."
    }


@router.get("/recent-applications")
def recent_applications(limit: int = 8, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.scalars(_application_scope(user, db).order_by(LoanApplication.created_at.desc()).limit(min(max(limit, 1), 50))).all()
    result = []
    for row in rows:
        applicant = db.get(Applicant, row.applicant_id)
        result.append({"id": row.id, "applicant_id": row.applicant_id, "applicant_name": (applicant.user.full_name if applicant and applicant.user else applicant.full_name if applicant else "Unknown"), "loan_amount": float(row.loan_amount), "purpose": row.purpose, "status": row.status, "created_at": row.created_at.isoformat() if row.created_at else None})
    return result


@router.get("/risk-distribution")
def risk_distribution(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    stmt = select(PredictionRecord)
    if user.role == "applicant":
        stmt = stmt.where(PredictionRecord.requested_by == user.id)
    rows = db.scalars(stmt).all()
    counts = {"Low": 0, "Medium": 0, "High": 0}
    for row in rows:
        counts["High" if row.distress_probability >= .5 else "Medium" if row.distress_probability >= .2 else "Low"] += 1
    return [{"risk_level": key, "count": value} for key, value in counts.items()]
