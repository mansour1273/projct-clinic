# routers/api/patient.py - نسخه درست و نهایی
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
import models
from schemas.patient import PatientCreate, PatientResponse
from typing import List

router = APIRouter(prefix="/api/patients")  # اینو حتماً بذار

@router.get("/")
def get_patients(db: Session = Depends(get_db)):
    return db.query(models.Patient).all()

@router.post("/")
def create_patient(patient: PatientCreate, db: Session = Depends(get_db)):
    db_patient = models.Patient(**patient.dict())
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    return db_patient