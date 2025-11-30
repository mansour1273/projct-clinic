# routers/api/specialty.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models

router = APIRouter(
    prefix="/api/specialties",
    tags=["specialties"]
)

@router.get("/")
def get_specialties(db: Session = Depends(get_db)):
    specs = db.query(models.Specialty).all()
    return [{"id": s.id, "name": s.name} for s in specs]

@router.post("/")
def create_specialty(data: dict, db: Session = Depends(get_db)):
    name = data.get("name", "").strip()
    if not name:
        raise HTTPException(400, "نام تخصص الزامی است")
    
    # اگر وجود داشت برگردون
    existing = db.query(models.Specialty).filter(models.Specialty.name == name).first()
    if existing:
        return {"id": existing.id, "name": existing.name}
    
    # ایجاد جدید
    new_spec = models.Specialty(name=name)
    db.add(new_spec)
    db.commit()
    db.refresh(new_spec)
    return {"id": new_spec.id, "name": new_spec.name}