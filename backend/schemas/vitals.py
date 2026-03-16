from datetime import datetime

from pydantic import BaseModel, ConfigDict


class VitalReadingResponse(BaseModel):
    id: int
    hr_bpm: float | None
    bp_sys: float | None
    bp_dia: float | None
    confidence: float
    quality: float
    bmi_snapshot: float | None
    measured_at: datetime

    model_config = ConfigDict(from_attributes=True)
