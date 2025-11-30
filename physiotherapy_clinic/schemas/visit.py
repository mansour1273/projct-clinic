from pydantic import BaseModel, Field
from typing import List
from typing import Optional
from uuid import UUID
from datetime import date, datetime

class VisitBase(BaseModel):
    patient_treatment_id: UUID = Field(..., description="درمان مرتبط")
    visit_date: date = Field(..., description="تاریخ ویزیت")
    shift: Optional[str] = Field(None, pattern="^(صبح|بعدازظهر)$", description="شیفت")
    notes: Optional[str] = Field(None, description="توضیحات")

class VisitCreate(VisitBase):
    pass

class VisitUpdate(BaseModel):
    visit_date: Optional[date] = None
    shift: Optional[str] = Field(None, pattern="^(صبح|بعدازظهر)$")
    notes: Optional[str] = None

class VisitResponse(VisitBase):
    id: UUID
    weekday: str
    patient_name: str
    treatment_type: str
    doctor_name: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class VisitSummary(BaseModel):
    total_visits: int
    visits_by_date: List[dict]
    visits_by_doctor: List[dict]
