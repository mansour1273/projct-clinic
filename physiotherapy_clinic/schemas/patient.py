from pydantic import BaseModel, Field
from typing import Optional, List
from uuid import UUID
from datetime import datetime

class PatientBase(BaseModel):
    national_id: str = Field(..., min_length=10, max_length=10, description="کد ملی")
    first_name: str = Field(..., max_length=50, description="نام")
    last_name: str = Field(..., max_length=70, description="نام خانوادگی")
    phone: Optional[str] = Field(None, max_length=11, description="تلفن")
    address: Optional[str] = Field(None, description="آدرس")
    insurance_base_id: Optional[UUID] = Field(None, description="بیمه پایه")
    insurance_supplementary_id: Optional[UUID] = Field(None, description="بیمه تکمیلی")
    supplementary_franchise: float = Field(0.0, ge=0, description="فرانشیز تکمیلی")
    tracking_code: Optional[str] = Field(None, max_length=30, description="کد رهگیری")
    preferred_shift: str = Field("صبح", description="شیفت ترجیحی")
    notes: Optional[str] = Field(None, description="توضیحات")

class PatientCreate(PatientBase):
    pass

class PatientUpdate(BaseModel):
    phone: Optional[str] = None
    address: Optional[str] = None
    insurance_base_id: Optional[UUID] = None
    insurance_supplementary_id: Optional[UUID] = None
    supplementary_franchise: Optional[float] = None
    tracking_code: Optional[str] = None
    preferred_shift: Optional[str] = None
    notes: Optional[str] = None

class PatientResponse(PatientBase):
    id: UUID
    full_name: str = Field(..., description="نام کامل")
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class PatientList(BaseModel):
    patients: List[PatientResponse]
    total: int
