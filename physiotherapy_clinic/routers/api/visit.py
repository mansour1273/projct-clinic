# routers/api/visit.py - CRUD کامل برای Visit
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from database import get_db
from models.visits import Visit
from models.patient_treatments import PatientTreatment
from models.patient_treatment_limbs import PatientTreatmentLimb
from models.appointments import Appointment
from core.audit import log_action
from pydantic import BaseModel
from uuid import UUID
from typing import Optional, List
from datetime import date

router = APIRouter(prefix="/api/visits", tags=["Visits"])

# ====================== Schemas ======================
class VisitCreate(BaseModel):
    treatment_id: UUID
    visit_date: date = date.today()
    shift: str = "صبح"  # یا بعدازظهر
    notes: Optional[str] = None

class VisitResponse(BaseModel):
    id: UUID
    treatment_id: UUID
    patient_national_id: str
    patient_full_name: str
    visit_date: date
    shift: str
    notes: Optional[str]
    sessions_done: int  # بعد از این ویزیت چند جلسه انجام شده

    class Config:
        from_attributes = True


# ====================== CRUD ======================

# 1. ثبت جلسه انجام شده (مهم‌ترین!)
@router.post("/create", response_model=VisitResponse, status_code=status.HTTP_201_CREATED)
def create_visit(
    data: VisitCreate,
    db: Session = Depends(get_db),
    request: Request = None
):
    # پیدا کردن درمان
    treatment = db.query(PatientTreatment).filter(PatientiteTreatment.id == data.treatment_id).first()
    if not treatment:
        raise HTTPException(404, "درمان یافت نشد")

    # چک کردن اینکه تعداد جلسات انجام شده از تجویزی بیشتر نشه
    if treatment.sessions_done >= treatment.sessions_prescribed:
        raise HTTPException(400, "تعداد جلسات انجام شده نمی‌تواند از تجویزی بیشتر باشد")

    # ثبت ویزیت
    visit = Visit(
        patient_treatment_id=treatment.id,
        visit_date=data.visit_date,
        shift=data.shift,
        notes=data.notes
    )
    db.add(visit)

    # افزایش خودکار تعداد جلسات انجام شده
    treatment.sessions_done += 1
    db.commit()
    db.refresh(visit)

    # پیدا کردن بیمار برای پاسخ
    from models.patient import Patient
    patient = db.query(Patient).filter(Patient.id == treatment.patient_id).first()

    log_action(db=db, request=request, action_type="create_visit", entity_type="Visit", entity_id=str(visit.id))
    return VisitResponse(
        id=visit.id,
        treatment_id=treatment.id,
        patient_national_id=patient.national_id,
        patient_full_name=f"{patient.first_name} {patient.last_name}",
        visit_date=visit.visit_date,
        shift=visit.shift,
        notes=visit.notes,
        sessions_done=treatment.sessions_done
    )


# 2. لیست تمام ویزیت‌ها (با فیلتر تاریخ)
@router.get("/", response_model=List[VisitResponse])
def list_visits(
    date_filter: Optional[date] = None,
    db: Session = Depends(get_db),
    request: Request = None
):
    query = db.query(Visit)
    if date_filter:
        query = query.filter(Visit.visit_date == date_filter)
    query = query.order_by(Visit.visit_date.desc())

    visits = query.all()
    result = []
    for v in visits:
        treatment = db.query(PatientTreatment).filter(PatientTreatment.id == v.patient_treatment_id).first()
        patient = db.query(Patient).filter(Patient.id == treatment.patient_id).first()
        result.append(VisitResponse(
            id=v.id,
            treatment_id=v.patient_treatment_id,
            patient_national_id=patient.national_id,
            patient_full_name=f"{patient.first_name} {patient.last_name}",
            visit_date=v.visit_date,
            shift=v.shift,
            notes=v.notes,
            sessions_done=treatment.sessions_done
        ))

    log_action(db=db, request=request, action_type="list_visits", entity_type="Visit")
    return result


# 3. جزئیات ویزیت
@router.get("/{visit_id}", response_model=VisitResponse)
def get_visit(visit_id: UUID, db: Session = Depends(get_db), request: Request = None):
    visit = db.query(Visit).filter(Visit.id == visit_id).first()
    if not visit:
        raise HTTPException(404, "ویزیت یافت نشد")

    treatment = db.query(PatientTreatment).filter(PatientTreatment.id == visit.patient_treatment_id).first()
    patient = db.query(Patient).filter(Patient.id == treatment.patient_id).first()

    log_action(db=db, request=request, action_type="get_visit", entity_type="Visit", entity_id=str(visit_id))
    return VisitResponse(
        id=visit.id,
        treatment_id=treatment.id,
        patient_national_id=patient.national_id,
        patient_full_name=f"{patient.first_name} {patient.last_name}",
        visit_date=visit.visit_date,
        shift=visit.shift,
        notes=visit.notes,
        sessions_done=treatment.sessions_done
    )


# 4. ویرایش ویزیت (مثلاً اضافه کردن یادداشت)
@router.put("/{visit_id}", response_model=VisitResponse)
def update_visit(
    visit_id: UUID,
    notes: Optional[str] = None,
    db: Session = Depends(get_db),
    request: Request = None
):
    visit = db.query(Visit).filter(Visit.id == visit_id).first()
    if not visit:
        raise HTTPException(404, "ویزیت یافت نشد")

    if notes is not None:
        visit.notes = notes

    db.commit()
    db.refresh(visit)

    treatment = db.query(PatientTreatment).filter(PatientTreatment.id == visit.patient_treatment_id).first()
    patient = db.query(Patient).filter(Patient.id == treatment.patient_id).first()

    log_action(db=db, request=request, action_type="update_visit", entity_type="Visit", entity_id=str(visit_id))
    return VisitResponse(
        id=visit.id,
        treatment_id=treatment.id,
        patient_national_id=patient.national_id,
        patient_full_name=f"{patient.first_name} {patient.last_name}",
        visit_date=visit.visit_date,
        shift=visit.shift,
        notes=visit.notes,
        sessions_done=treatment.sessions_done
    )


# 5. حذف ویزیت (فقط اگر آخرین جلسه باشه → sessions_done کم میشه)
@router.delete("/{visit_id}")
def delete_visit(visit_id: UUID, db: Session = Depends(get_db), request: Request = None):
    visit = db.query(Visit).filter(Visit.id == visit_id).first()
    if not visit:
        raise HTTPException(404, "ویزیت یافت نشد")

    treatment = db.query(PatientTreatment).filter(PatientTreatment.id == visit.patient_treatment_id).first()
    treatment.sessions_done -= 1
    db.delete(visit)
    db.commit()

    log_action(db=db, request=request, action_type="delete_visit", entity_type="Visit", entity_id=str(visit_id))
    return {"message": "ویزیت حذف شد و تعداد جلسات انجام شده کاهش یافت"}