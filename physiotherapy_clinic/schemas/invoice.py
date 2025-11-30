from pydantic import BaseModel, Field
from typing import Optional, List
from uuid import UUID
from datetime import date, datetime

class InvoiceBase(BaseModel):
    patient_id: UUID = Field(..., description="بیمار")
    patient_treatment_id: Optional[UUID] = Field(None, description="درمان مرتبط")
    doctor_id: Optional[UUID] = Field(None, description="پزشک")
    treatment_sessions: int = Field(..., gt=0, description="تعداد جلسات")
    treated_limbs: Optional[List[str]] = Field(None, description="اعضای تحت درمان")
    total_amount: float = Field(..., gt=0, description="مبلغ کل")
    paid_amount: float = Field(0, ge=0, description="مبلغ پرداخت شده")
    payment_method: str = Field(
        ..., 
        pattern="^(نقد|کارت|بیمه|حواله)$",
        description="روش پرداخت"
    )
    notes: Optional[str] = Field(None, description="توضیحات")

class InvoiceCreate(InvoiceBase):
    pass

class InvoiceUpdate(BaseModel):
    paid_amount: Optional[float] = Field(None, ge=0)
    payment_method: Optional[str] = Field(
        None, 
        pattern="^(نقد|کارت|بیمه|حواله)$"
    )
    notes: Optional[str] = None

class InvoiceResponse(InvoiceBase):
    id: UUID
    due_amount: float
    invoice_date: date
    patient_name: str
    doctor_name: Optional[str]
    treatment_type: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

class FinancialReport(BaseModel):
    total_revenue: float
    total_pending: float
    revenue_by_payment_method: List[dict]
    monthly_trend: List[dict]
