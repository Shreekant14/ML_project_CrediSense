from __future__ import annotations
import json
from pathlib import Path
import joblib
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, require_roles
from app.database.session import get_db
from app.models import User, ModelVersion, PredictionRecord, AuditLog, LoanApplication
from app.schemas.prediction import DistressPredictionInput
from app.ml.pipeline import ALGORITHM
from app.services.audit import record_audit

router = APIRouter(prefix="/predictions", tags=["risk predictions"])
PREDICTION_ROLES = ("admin", "loan_officer")
FEATURES = [
    "RevolvingUtilizationOfUnsecuredLines", "age", "NumberOfTime30-59DaysPastDueNotWorse",
    "DebtRatio", "MonthlyIncome", "NumberOfOpenCreditLinesAndLoans", "NumberOfTimes90DaysLate",
    "NumberRealEstateLoansOrLines", "NumberOfTime60-89DaysPastDueNotWorse", "NumberOfDependents",
]

def _active_model(db: Session) -> ModelVersion:
    model = db.scalars(select(ModelVersion).where(ModelVersion.algorithm == ALGORITHM, ModelVersion.is_active.is_(True)).order_by(ModelVersion.created_at.desc())).first()
    if not model:
        raise HTTPException(status_code=409, detail="No trained three-algorithm ensemble is available. Train the ensemble first.")
    path = Path(model.artifact_path)
    if not path.is_file():
        raise HTTPException(status_code=503, detail="The saved model artifact is missing. Please retrain the model.")
    return model

@router.post("", status_code=201)
def create_prediction(payload: DistressPredictionInput, db: Session = Depends(get_db), user: User = Depends(require_roles(*PREDICTION_ROLES))):
    model_version = _active_model(db)
    application_id = getattr(payload, "application_id", None)
    application = db.get(LoanApplication, application_id) if application_id else None
    if application_id and not application:
        raise HTTPException(status_code=404, detail="Linked loan application not found")
    values = payload.model_dump(by_alias=True, exclude={"application_id"})
    row = pd.DataFrame([{name: values.get(name) for name in FEATURES}])
    try:
        estimator = joblib.load(model_version.artifact_path)
        probability = float(estimator.predict_proba(row)[0][1])
        predicted_class = int(estimator.predict(row)[0])
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(exc)[:300]}")
    record = PredictionRecord(
        model_version_id=model_version.id, requested_by=user.id,
        applicant_id=application.applicant_id if application else None, application_id=application.id if application else None,
        distress_probability=probability, predicted_class=predicted_class,
        input_json=json.dumps(values, allow_nan=False),
    )
    db.add(record)
    db.add(AuditLog(user_id=user.id, action="DISTRESS_PREDICTION_CREATED", entity_type="prediction", detail=f"model_version_id={model_version.id}"))
    db.commit(); db.refresh(record)
    return {
        "id": record.id, "distress_probability": probability, "predicted_class": predicted_class,
        "model_algorithm": model_version.algorithm, "model_version": model_version.version,
        "target": "SeriousDlqin2yrs",
        "target_meaning": "Serious delinquency within the dataset's two-year observation period",
        "disclaimer": "Educational decision-support estimate only; not a loan default probability, credit decision, or lending recommendation.",
        "created_at": record.created_at.isoformat() if record.created_at else None,
    }

@router.get("")
def list_predictions(limit: int = Query(default=50, ge=1, le=200), db: Session = Depends(get_db), user: User = Depends(require_roles(*PREDICTION_ROLES))):
    rows = db.scalars(select(PredictionRecord).where(PredictionRecord.requested_by == user.id).order_by(PredictionRecord.created_at.desc()).limit(limit)).all()
    return [{"id": r.id, "distress_probability": r.distress_probability, "predicted_class": r.predicted_class,
             "model_version_id": r.model_version_id, "application_id": r.application_id, "applicant_id": r.applicant_id, "created_at": r.created_at.isoformat() if r.created_at else None} for r in rows]

@router.get("/{prediction_id}")
def get_prediction(prediction_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles(*PREDICTION_ROLES))):
    row = db.get(PredictionRecord, prediction_id)
    if not row: raise HTTPException(status_code=404, detail="Prediction not found")
    if user.role != "admin" and row.requested_by != user.id:
        raise HTTPException(status_code=403, detail="You can only view predictions you created")
    model = db.get(ModelVersion, row.model_version_id)
    return {"id": row.id, "distress_probability": row.distress_probability, "predicted_class": row.predicted_class,
            "input": json.loads(row.input_json), "application_id": row.application_id, "applicant_id": row.applicant_id, "model_algorithm": model.algorithm if model else "Random Forest",
            "model_version": model.version if model else "unknown", "created_at": row.created_at.isoformat() if row.created_at else None,
            "target": "SeriousDlqin2yrs", "target_meaning": "Serious delinquency within the dataset's two-year observation period",
            "disclaimer": "Educational decision-support estimate only; not a loan default probability, credit decision, or lending recommendation."}
