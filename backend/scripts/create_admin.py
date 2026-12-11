"""Create an administrator from BOOTSTRAP_ADMIN_* environment variables."""
from sqlalchemy import select
from app.core.config import settings
from app.core.security import hash_password
from app.database.session import Base, engine, SessionLocal
from app.models import User

if not settings.bootstrap_admin_email or not settings.bootstrap_admin_password:
    raise SystemExit("Set BOOTSTRAP_ADMIN_EMAIL and BOOTSTRAP_ADMIN_PASSWORD first")
Base.metadata.create_all(bind=engine)
with SessionLocal() as db:
    email = settings.bootstrap_admin_email.lower()
    user = db.scalar(select(User).where(User.email == email))
    if user:
        print(f"Administrator already exists: {email}")
    else:
        db.add(User(full_name=settings.bootstrap_admin_name, email=email, password_hash=hash_password(settings.bootstrap_admin_password), role="admin"))
        db.commit()
        print(f"Administrator created: {email}")
