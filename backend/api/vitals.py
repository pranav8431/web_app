from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.api.deps import get_current_user
from backend.db.session import get_db
from backend.models.profile import Profile
from backend.models.user import User
from backend.models.vital_reading import VitalReading
from backend.schemas.vitals import VitalReadingResponse


router = APIRouter(prefix="/vitals", tags=["vitals"])


@router.get("/history", response_model=list[VitalReadingResponse])
def vitals_history(
    limit: int = 25,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = (
        db.query(VitalReading)
        .filter(VitalReading.user_id == current_user.id)
        .order_by(VitalReading.measured_at.desc())
    )
    return q.limit(max(1, min(100, limit))).all()


@router.get("/latest", response_model=VitalReadingResponse | None)
def latest_vital(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return (
        db.query(VitalReading)
        .filter(VitalReading.user_id == current_user.id)
        .order_by(VitalReading.measured_at.desc())
        .first()
    )


@router.get("/disclaimer")
def disclaimer():
    return {
        "message": "Wellness estimate only. Not for diagnosis or medical decision making.",
        "warnings": [
            "Ensure good lighting and keep your face centered.",
            "Avoid head movement for 10-20 seconds for stable estimates.",
        ],
    }
