# schemas/doctor.py
from pydantic import BaseModel
from uuid import UUID
from typing import Optional
from datetime import datetime

class DoctorResponse(BaseModel):
    id: UUID
    first_name: str
    last_name: str
    specialty: Optional[str] = None
    is_active: bool = True
    created_at: Optional[datetime] = None

    # full_name رو خودمون می‌سازیم چون توی دیتابیس نیست
    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    class Config:
        from_attributes = True   # برای Pydantic v2 (مهم!)
        # اگر ارور دادی → orm_mode = True بذار