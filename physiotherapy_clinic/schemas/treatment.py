from pydantic import BaseModel, Field
from typing import Optional, List
from uuid import UUID
from datetime import datetime

class TreatmentBase(BaseModel):
    patient_id: UUID = Field(..., description="بیمار")
    doctor_id: UUID = Field(..., description="پزشک")
    treatment_type: str = Field(
        ..., 
        description="نوع درمان",
        pattern="^(IR|US|TENS|EXE|لیزر|لیزر پرتوان|شاک ویو|CPM)$"
    )
    sessions_prescribed: int = Field(..., gt=0, description="تعداد جلسات تجویز شده")
    sessions_done: int = Field(0, ge=0, description="جلسات انجام شده")
    notes: Optional[str] = Field(None, description="توضیحات")

class TreatmentCreate(TreatmentBase):
    limb_ids: List[UUID] = Field(..., description="لیست اعضای تحت درمان")

class TreatmentUpdate(BaseModel):
    sessions_done: Optional[int] = Field(None, ge=0)
    notes: Optional[str] = None

class LimbSimple(BaseModel):
    id: UUID
    name: str

class TreatmentResponse(TreatmentBase):
    id: UUID
    limbs: List[LimbSimple]
    patient_name: str
    doctor_name: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class TreatmentStats(BaseModel):
    total_sessions_prescribed: int
    total_sessions_done: int
    completion_rate: float
