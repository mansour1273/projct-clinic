# routers/api/treatment.py - CRUD کامل برای PatientTreatment
from fastapi import APIRouter, Depends, HTTPException, Request, status, Query
from sqlalchemy.orm import Session
from database import get_db
from models.patient_treatments import PatientTreatment
from models.patient_treatment_limbs import PatientTreatmentLimb
from models.patients import Patient
from models.doctors import Doctor
from models.limbs import Limb
from core.audit import log_action
from pydantic import BaseModel
from uuid import UUID
from typing import List, Optional
from datetime import datetime

router = APIRouter(prefix="/api/treatments", tags=["Treatments"])

# ====================== Schemas ======================
class TreatmentLimb(BaseModel):
    limb_id: UUID
    name: str

class TreatmentCreate(BaseModel):
    national_id: str                                 # کد ملی بیمار
    doctor_id: UUID                                  # فقط دکتر اعظمی الان
    treatment_type: str = "فیزیوتراپی"             # یا لیزر، الکترو و ...
    sessions_prescribed: int                         # تعداد جلسات تجویزی
    limb_names: List[str]                            # مثلاً ["کمر", "زانو راست"]
    notes: Optional[str] = None

class TreatmentUpdate(BaseModel):
    treatment_type: Optional[str] = None
    sessions_prescribed: Optional[int] = None
    notes: Optional[str] = None
    limb_names: Optional[List[str]] = None   # برای تغییر اعضا

class TreatmentResponse(BaseModel):
    id: UUID
    patient_id: UUID
    patient_national_id: str
    patient_full_name: str
    doctor_id: UUID
    treatment_type: str
    sessions_prescribed: int
    sessions_done: int
    limbs: List[str]
    notes: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ====================== CRUD ======================

# 1. ثبت دوره درمان جدید
@router.post("/create", response_model=TreatmentResponse, status_code=status.HTTP_201_CREATED)
def create_treatment(
    data: TreatmentCreate,
    db: Session = Depends(get_db),
    request: Request = None
):
    # پیدا کردن بیمار
    patient = db.query(Patient).filter(Patient.national_id == data.national_id).first()
    if not patient:
        raise HTTPException(404, "بیمار با این کد ملی یافت نشد")

    # چک کردن دکتر
    if not db.query(Doctor).filter(Doctor.id == data.doctor_id).first():
        raise HTTPException(404, "دکتر یافت نشد")

    # ساخت درمان
    treatment = PatientTreatment(
        patient_id=patient.id,
        doctor_id=data.doctor_id,
        treatment_type=data.treatment_type,
        sessions_prescribed=data.sessions_prescribed,
        sessions_done=0,
        notes=data.notes
    )
    db.add(treatment)
    db.flush()

    # اضافه کردن اعضا
    for name in data.limb_names:
        limb = db.query(Limb).filter(Limb.name == name).first()
        if not limb:
            raise HTTPException(400, f"عضو '{name}' در سیستم موجود نیست")
        db.add(PatientTreatmentLimb(patient_treatment_id=treatment.id, limb_id=limb.id))

    db.commit()
    db.refresh(treatment)

    # پاسخ کامل
    response = TreatmentResponse(
        id=treatment.id,
        patient_id=treatment.patient_id,
        patient_national_id=patient.national_id,
        patient_full_name=f"{patient.first_name} {patient.last_name}",
        doctor_id=treatment.doctor_id,
        treatment_type=treatment.treatment_type,
        sessions_prescribed=treatment.sessions_prescribed,
        sessions_done=treatment.sessions_done,
        limbs=[limb.name for limb in treatment.limbs],
        notes=treatment.notes,
        created_at=treatment.created_at
    )

    log_action(db=db, request=request, action_type="create_treatment", entity_type="Treatment", entity_id=str(treatment.id))
    return response


# 2. لیست تمام درمان‌ها
@router.get("/", response_model=List[TreatmentResponse])
def list_treatments(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    request: Request = None
):
    treatments = db.query(PatientTreatment).offset(skip).limit(limit).all()
    result = []
    for t in treatments:
        patient = db.query(Patient).filter(Patient.id == t.patient_id).first()
        result.append(TreatmentResponse(
            id=t.id,
            patient_id=t.patient_id,
            patient_national_id=patient.national_id,
            patient_full_name=f"{patient.first_name} {patient.last_name}",
            doctor_id=t.doctor_id,
            treatment_type=t.treatment_type,
            sessions_prescribed=t.sessions_prescribed,
            sessions_done=t.sessions_done,
            limbs=[l.name for l in t.limbs],
            notes=t.notes,
            created_at=t.created_at
        ))
    log_action(db=db, request=request, action_type="list_treatments", entity_type="Treatment")
    return result


# 3. جزئیات درمان
@router.get("/{treatment_id}", response_model=TreatmentResponse)
def get_treatment(treatment_id: UUID, db: Session = Depends(get_db), request: Request = None):
    treatment = db.query(PatientTreatment).filter(PatientTreatment.id == treatment_id).first()
    if not treatment:
        raise HTTPException(404, "درمان یافت نشد")
    
    patient = db.query(Patient).filter(Patient.id == treatment.patient_id).first()
    response = TreatmentResponse(
        id=treatment.id,
        patient_id=treatment.patient_id,
        patient_national_id=patient.national_id,
        patient_full_name=f"{patient.first_name} {patient.last_name}",
        doctor_id=treatment.doctor_id,
        treatment_type=treatment.treatment_type,
        sessions_prescribed=treatment.sessions_prescribed,
        sessions_done=treatment.sessions_done,
        limbs=[l.name for l in treatment.limbs],
        notes=treatment.notes,
        created_at=treatment.created_at
    )
    log_action(db=db, request=request, action_type="get_treatment", entity_type="Treatment", entity_id=str(treatment_id))
    return response


# 4. ویرایش درمان (مثلاً تغییر تعداد جلسات یا اعضا)
@router.put("/{treatment_id}", response_model=TreatmentResponse)
def update_treatment(
    treatment_id: UUID,
    data: TreatmentUpdate,
    db: Session = Depends(get_db),
    request: Request = None
):
    treatment = db.query(PatientTreatment).filter(PatientTreatment.id == treatment_id).first()
    if not treatment:
        raise HTTPException(404, "درمان یافت نشد")

    if data.treatment_type:
        treatment.treatment_type = data.treatment_type
    if data.sessions_prescribed:
        treatment.sessions_prescribed = data.sessions_prescribed
    if data.notes is not None:
        treatment.notes = data.notes

    # تغییر اعضا
    if data.limb_names is not None:
        db.query(PatientTreatmentLimb).filter(PatientTreatmentLimb.patient_treatment_id == treatment_id).delete()
        for name in data.limb_names:
            limb = db.query(Limb).filter(Limb.name == name).first()
            if not limb:
                raise HTTPException(400, f"عضو '{name}' موجود نیست")
            db.add(PatientTreatmentLimb(patient_treatment_id=treatment_id, limb_id=limb.id))

    db.commit()
    db.refresh(treatment)
    patient = db.query(Patient).filter(Patient.id == treatment.patient_id).first()

    log_action(db=db, request=request, action_type="update_treatment", entity_type="Treatment", entity_id=str(treatment_id))
    return TreatmentResponse(
        id=treatment.id,
        patient_id=treatment.patient_id,
        patient_national_id=patient.national_id,
        patient_full_name=f"{patient.first_name} {patient.last_name}",
        doctor_id=treatment.doctor_id,
        treatment_type=treatment.treatment_type,
        sessions_prescribed=treatment.sessions_prescribed,
        sessions_done=treatment.sessions_done,
        limbs=[l.name for l in treatment.limbs],
        notes=treatment.notes,
        created_at=treatment.created_at
    )


# 5. حذف درمان (فقط اگر جلسه‌ای ثبت نشده باشه)
@router.delete("/{treatment_id}")
def delete_treatment(treatment_id: UUID, db: Session = Depends(get_db), request: Request = None):
    treatment = db.query(PatientTreatment).filter(PatientTreatment.id == treatment_id).first()
    if not treatment:
        raise HTTPException(404, "درمان یافت نشد")
    if treatment.sessions_done > 0:
        raise HTTPException(400, "نمی‌توان درمان دارای جلسه انجام شده را حذف کرد")

    db.delete(treatment)
    db.commit()

    log_action(db=db, request=request, action_type="delete_treatment", entity_type="Treatment", entity_id=str(treatment_id))
    return {"message": "درمان با موفقیت حذف شد"}