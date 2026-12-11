from fastapi import APIRouter

router = APIRouter(prefix="/demo", tags=["demo"])

@router.get("/summary")
def demo_summary():
    """Temporary dashboard payload; replace with database-backed analytics in Phase 2."""
    return {
        "total_applications": 0,
        "pending_review": 0,
        "high_risk_predictions": 0,
        "average_default_probability": None,
        "notice": "No application data has been loaded yet."
    }
