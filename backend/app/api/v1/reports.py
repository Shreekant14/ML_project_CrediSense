import csv
import io
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.api.deps import get_current_user, require_roles
from app.models import User, Applicant, LoanApplication, PredictionRecord

router = APIRouter(prefix="/reports", tags=["reports"])

@router.get("/applications.csv")
def applications_csv(db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "loan_officer"))):
    rows = db.scalars(select(LoanApplication).order_by(LoanApplication.created_at.desc())).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["application_id", "applicant_id", "applicant_name", "loan_amount", "annual_income", "loan_term_months", "purpose", "monthly_debt", "credit_score", "status", "created_at"])
    for row in rows:
        applicant = db.get(Applicant, row.applicant_id)
        name = applicant.user.full_name if applicant and applicant.user else applicant.full_name if applicant else ""
        writer.writerow([row.id, row.applicant_id, name, row.loan_amount, row.annual_income, row.loan_term_months, row.purpose, row.monthly_debt, row.credit_score, row.status, row.created_at.isoformat() if row.created_at else ""])
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=credisense_applications.csv"})

@router.get("/predictions.csv")
def predictions_csv(db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "loan_officer"))):
    rows = db.scalars(select(PredictionRecord).order_by(PredictionRecord.created_at.desc())).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["prediction_id", "application_id", "applicant_id", "distress_probability", "predicted_class", "model_version_id", "created_at"])
    for row in rows:
        writer.writerow([row.id, row.application_id, row.applicant_id, row.distress_probability, row.predicted_class, row.model_version_id, row.created_at.isoformat() if row.created_at else ""])
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=credisense_predictions.csv"})
