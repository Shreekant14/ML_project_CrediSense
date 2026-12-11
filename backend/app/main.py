from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text, select
from app.core.config import settings
from app.database.session import Base, engine, SessionLocal
from app.models import User
from app.core.security import hash_password
from app.api.v1 import health, demo, ml, predictions, analytics

app = FastAPI(title="CrediSense", version="1.0.0", description="Local college project for Random Forest financial-distress estimation.")
app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def initialize_database():
    Base.metadata.create_all(bind=engine)
    inspector = inspect(engine)
    if "predictions" in inspector.get_table_names():
        columns = {column["name"] for column in inspector.get_columns("predictions")}
        if "application_id" not in columns:
            with engine.begin() as connection:
                connection.execute(text("ALTER TABLE predictions ADD COLUMN application_id INTEGER NULL REFERENCES loan_applications(id) ON DELETE SET NULL"))
                connection.execute(text("CREATE INDEX IF NOT EXISTS ix_predictions_application_id ON predictions (application_id)"))
    # Keep an existing admin as the local system identity; create one only for a fresh database.
    with SessionLocal() as db:
        existing = db.scalar(select(User).where(User.is_active.is_(True), User.role == "admin").order_by(User.id.asc()))
        if not existing and settings.bootstrap_admin_email and settings.bootstrap_admin_password:
            db.add(User(full_name=settings.bootstrap_admin_name, email=settings.bootstrap_admin_email.lower(), password_hash=hash_password(settings.bootstrap_admin_password), role="admin", is_active=True))
            db.commit()

app.include_router(health.router, prefix=settings.api_v1_prefix)
app.include_router(demo.router, prefix=settings.api_v1_prefix)
app.include_router(ml.router, prefix=settings.api_v1_prefix)
app.include_router(predictions.router, prefix=settings.api_v1_prefix)
app.include_router(analytics.router, prefix=settings.api_v1_prefix)

@app.get("/", tags=["system"])
def root():
    return {"message": "CrediSense is running", "docs": "/docs", "health": f"{settings.api_v1_prefix}/health", "version": "1.0.0"}
