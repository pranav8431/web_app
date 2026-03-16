from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.api.deps import get_current_user
from backend.db.session import get_db
from backend.models.profile import Profile
from backend.models.user import User
from backend.schemas.profile import ProfileResponse, ProfileUpsertRequest, calculate_bmi


router = APIRouter(prefix="/profile", tags=["profile"])


@router.get("", response_model=ProfileResponse | None)
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    return profile


@router.put("", response_model=ProfileResponse)
def upsert_profile(
    payload: ProfileUpsertRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    bmi = calculate_bmi(payload.height_cm, payload.weight_kg)
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()

    if not profile:
        profile = Profile(
            user_id=current_user.id,
            name=payload.name,
            age=payload.age,
            height_cm=payload.height_cm,
            weight_kg=payload.weight_kg,
            bmi=bmi,
        )
        db.add(profile)
    else:
        profile.name = payload.name
        profile.age = payload.age
        profile.height_cm = payload.height_cm
        profile.weight_kg = payload.weight_kg
        profile.bmi = bmi

    db.commit()
    db.refresh(profile)
    return profile
