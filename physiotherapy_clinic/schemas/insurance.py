# schemas/insurance.py
from pydantic import BaseModel
from uuid import UUID
from typing import Optional

# بیمه پایه (id: int)
class InsuranceBaseCreate(BaseModel):
    name: str
    short_name: Optional[str] = None
    requires_tracking_code: bool = False

class InsuranceBaseResponse(InsuranceBaseCreate):
    id: int
    active: bool = True

    class Config:
        from_attributes = True


# بیمه تکمیلی (id: UUID → به string تبدیل می‌شه)
class InsuranceSuppCreate(BaseModel):
    name: str
    short_name: Optional[str] = None
    default_franchise: float = 0.0

class InsuranceSuppResponse(BaseModel):
    id: UUID
    name: str
    short_name: Optional[str] = None
    default_franchise: float = 0.0
    active: bool = True

    class Config:
        from_attributes = True
        json_encoders = {
            UUID: str  # مهم! UUID رو خودکار به string تبدیل می‌کنه
        }