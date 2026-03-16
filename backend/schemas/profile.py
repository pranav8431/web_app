from pydantic import BaseModel, ConfigDict, Field


def calculate_bmi(height_cm: float, weight_kg: float) -> float:
    height_m = height_cm / 100.0
    return round(weight_kg / (height_m * height_m), 2)


class ProfileUpsertRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    age: int = Field(ge=1, le=120)
    height_cm: float = Field(gt=30, lt=260)
    weight_kg: float = Field(gt=10, lt=400)


class ProfileResponse(BaseModel):
    name: str
    age: int
    height_cm: float
    weight_kg: float
    bmi: float

    model_config = ConfigDict(from_attributes=True)
