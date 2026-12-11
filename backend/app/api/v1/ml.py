from __future__ import annotations
import json, uuid
from datetime import datetime, timezone
from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.api.deps import require_roles
from app.database.session import get_db, SessionLocal
from app.models import DatasetRecord, TrainingRun, ModelVersion, AuditLog, User
from app.ml.pipeline import inspect_csv, train_model, ALGORITHM

router=APIRouter(prefix="/ml", tags=["machine-learning"])
DATA_DIR=Path("/ml/data/raw")
ALLOWED_ROLES=("admin",)

def _run_training(run_id:int, dataset_path:str):
    db=SessionLocal()
    run=db.get(TrainingRun,run_id)
    if not run:
        db.close(); return
    try:
        run.status="RUNNING"; db.commit()
        report=train_model(dataset_path)
        # Keep a single fixed champion: each successful run replaces the active version.
        db.query(ModelVersion).update({ModelVersion.is_active:False})
        db.add(ModelVersion(training_run_id=run_id,algorithm=ALGORITHM,version=report["version"],
            artifact_path=report["artifact_path"],metrics_json=json.dumps(report["metrics"]),is_active=True))
        run.status="COMPLETED"; run.metrics_json=json.dumps(report); run.completed_at=datetime.now(timezone.utc)
        db.commit()
    except Exception as exc:
        db.rollback()
        run=db.get(TrainingRun,run_id)
        if run:
            run.status="FAILED"; run.error_message=str(exc)[:2000]; run.completed_at=datetime.now(timezone.utc); db.commit()
    finally:
        db.close()

@router.post("/datasets/upload")
async def upload_dataset(file:UploadFile=File(...), user:User=Depends(require_roles(*ALLOWED_ROLES)), db:Session=Depends(get_db)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(400,"Upload a CSV file.")
    DATA_DIR.mkdir(parents=True,exist_ok=True)
    path=DATA_DIR/f"dataset_{uuid.uuid4().hex}.csv"
    content=await file.read()
    if len(content)>100*1024*1024:
        raise HTTPException(413,"CSV exceeds the 100 MB upload limit.")
    path.write_bytes(content)
    try:
        info=inspect_csv(str(path))
    except Exception as exc:
        path.unlink(missing_ok=True); raise HTTPException(422,str(exc))
    record=DatasetRecord(name=file.filename[:255],file_path=str(path),target_column=info["target"],row_count=info["rows"],column_count=info["columns"],status="READY",uploaded_by=user.id)
    db.add(record); db.add(AuditLog(user_id=user.id,action="DATASET_UPLOADED",entity_type="dataset",detail=file.filename)); db.commit(); db.refresh(record)
    return {"id":record.id,"name":record.name,"rows":record.row_count,"columns":record.column_count,"target":record.target_column,"class_counts":info["class_counts"],"status":record.status}

@router.get("/datasets")
def list_datasets(user:User=Depends(require_roles(*ALLOWED_ROLES)),db:Session=Depends(get_db)):
    rows=db.scalars(select(DatasetRecord).order_by(DatasetRecord.created_at.desc())).all()
    return [{"id":r.id,"name":r.name,"rows":r.row_count,"columns":r.column_count,"target":r.target_column,"status":r.status,"created_at":r.created_at} for r in rows]

@router.post("/train/{dataset_id}")
def start_training(dataset_id:int,background_tasks:BackgroundTasks,user:User=Depends(require_roles(*ALLOWED_ROLES)),db:Session=Depends(get_db)):
    dataset=db.get(DatasetRecord,dataset_id)
    if not dataset: raise HTTPException(404,"Dataset not found")
    run=TrainingRun(dataset_id=dataset.id,requested_by=user.id,status="QUEUED")
    db.add(run); db.add(AuditLog(user_id=user.id,action="THREE_ALGORITHM_ENSEMBLE_TRAINING_STARTED",entity_type="training_run",detail=f"dataset_id={dataset.id}")); db.commit(); db.refresh(run)
    background_tasks.add_task(_run_training,run.id,dataset.file_path)
    return {"training_run_id":run.id,"status":run.status,"message":"Three-algorithm ensemble training queued. Poll the run endpoint for status."}

@router.get("/runs/{run_id}")
def get_run(run_id:int,user:User=Depends(require_roles(*ALLOWED_ROLES)),db:Session=Depends(get_db)):
    run=db.get(TrainingRun,run_id)
    if not run: raise HTTPException(404,"Training run not found")
    return {"id":run.id,"dataset_id":run.dataset_id,"status":run.status,"metrics":json.loads(run.metrics_json) if run.metrics_json else None,"error":run.error_message,"created_at":run.created_at,"completed_at":run.completed_at}

@router.get("/models")
def get_fixed_model(user:User=Depends(require_roles(*ALLOWED_ROLES)),db:Session=Depends(get_db)):
    # Deliberately return one fixed model only; older experimental models are not exposed in the UI.
    model=db.scalars(select(ModelVersion).where(ModelVersion.algorithm==ALGORITHM).order_by(ModelVersion.created_at.desc())).first()
    if not model: return {"available":False,"algorithm":ALGORITHM,"message":"Train the three-algorithm ensemble to create the first version."}
    return {"available":True,"id":model.id,"training_run_id":model.training_run_id,"algorithm":ALGORITHM,"version":model.version,"metrics":json.loads(model.metrics_json),"is_active":model.is_active,"created_at":model.created_at}
