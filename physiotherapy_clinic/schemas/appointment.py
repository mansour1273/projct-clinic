from pydantic import BaseModel, Field
from typing import List
from typing import Optional
from uuid import UUID
from datetime import date, datetime

class AppointmentBase(BaseModel):
    patient_id: UUID = Field(..., description="بیمار")
    patient_treatment_id: Optional[UUID] = Field(None, description="درمان مرتبط")
    appointment_date: date = Field(..., description="تاریخ نوبت")
    shift: str = Field(..., pattern="^(صبح|بعدازظهر)$", description="شیفت")
    notes: Optional[str] = Field(None, description="توضیحات")

class AppointmentCreate(AppointmentBase):
    pass

class AppointmentUpdate(BaseModel):
    appointment_date: Optional[date] = None
    shift: Optional[str] = Field(None, pattern="^(صبح|بعدازظهر)$")
    status: Optional[str] = Field(
        None, 
        pattern="^(برنامه‌ریزی شده|تغییر یافته|لغو شده)$"
    )
    notes: Optional[str] = None

class AppointmentResponse(AppointmentBase):
    id: UUID
    status: str
    weekday: str
    patient_name: str
    treatment_type: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class AppointmentCalendar(BaseModel):
    date: date
    weekday: str
    morning_slots: List['AppointmentResponse']
    afternoon_slots: List['AppointmentResponse']
