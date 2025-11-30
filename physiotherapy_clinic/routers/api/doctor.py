# routers/api/doctor.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
import models

router = APIRouter(
    prefix="/api/doctors",   # حتماً این خط باشه!
    tags=["doctors"]
)

@router.get("/")
def get_doctors(db: Session = Depends(get_db)):
    doctors = db.query(models.Doctor).all()
    return [{
        "id": d.id,
        "first_name": d.first_name,
        "last_name": d.last_name,
        "specialty_name": d.specialty.name if d.specialty else "نامشخص",
        "phone": d.phone,
        "address": d.address
    } for d in doctors]

@router.post("/")
def create_doctor(data: dict, db: Session = Depends(get_db)):
    doctor = models.Doctor(
        first_name=data["first_name"],
        last_name=data["last_name"],
        specialty_id=data["specialty_id"],
        phone=data["phone"],
        address=data.get("address")
    )
    db.add(doctor)
    db.commit()
    db.refresh(doctor)
    return {"message": "دکتر ثبت شد", "id": doctor.id}

@router.delete("/{id}")
def delete_doctor(id: int, db: Session = Depends(get_db)):
    doctor = db.query(models.Doctor).filter(models.Doctor.id == id).first()
    if not doctor:
        return {"error": "دکتر پیدا نشد"}
    db.delete(doctor)
    db.commit()
    return {"message": "حذف شد"}