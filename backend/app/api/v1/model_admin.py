from fastapi import APIRouter, Depends, HTTPException
from app.models import User
from app.api.deps import require_roles

router = APIRouter(prefix="/models", tags=["model administration"])

@router.post("/train")
def train_model(user: User = Depends(require_roles("admin"))):
    raise HTTPException(status_code=501, detail="Training pipeline is introduced in Phase 3. This endpoint is restricted to administrators.")

@router.post("/compare")
def compare_models(user: User = Depends(require_roles("admin"))):
    raise HTTPException(status_code=501, detail="Model comparison is introduced in Phase 3. This endpoint is restricted to administrators.")

@router.patch("/{model_id}/activate")
def activate_model(model_id: int, user: User = Depends(require_roles("admin"))):
    raise HTTPException(status_code=501, detail="Model registry is introduced in Phase 3. This endpoint is restricted to administrators.")
