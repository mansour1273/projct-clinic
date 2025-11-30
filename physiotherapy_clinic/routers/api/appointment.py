# routers/api/appointment.py - CRUD کامل برای Appointment
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from database import get_db
from models.appointments import Appointment
from models.patients import Patient
from models.patient_treatments import PatientTreatment
from models.patient_treatment_limbs import PatientTreatmentLimb
from core.audit import log_action
from pydantic import BaseModel
from uuid import UUID
from typing import Optional, List
from datetime import date

router = APIRouter(prefix="/api/appointments", tags=["Appointments"])

# ====================== Schemas ======================
class AppointmentCreate(BaseModel):
    national_id: str
    treatment_id: Optional[UUID] = None
    appointment_date: date
    shift: str  # "صبح" یا "بعدازظهر"

class AppointmentUpdate(BaseModel):
    treatment_id: Optional[UUID] = None
    appointment_date: Optional[date] = None
    shift: Optional[str] = None
    status: Optional[str] = None  # برنامه‌ریزی شده، انجام شده، لغو شده

class AppointmentResponse(BaseModel):
    id: UUID
    patient_id: UUID
    patient_national_id: str
    patient_full_name: str
    treatment_id: Optional[UUID]
    appointment_date: date
    shift: str
    status: str
    created_at: str

    class Config:
        from_attributes = True


# ====================== CRUD ======================

# 1. ثبت نوبت جدید
@router.post("/create", response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED)
def create_appointment(
    data: AppointmentCreate,
    db: Session = Depends(get_db),
    request: Request = None
):
    # پیدا کردن بیمار
    patient = db.query(Patient).filter(Patient.national_id == data.national_id).first()
    if not patient:
        raise HTTPException(404, "بیمار یافت نشد")

    # جلوگیری از تداخل نوبت
    conflict = db.query(Appointment).filter(
        Appointment.patient_id == patient.id,
        Appointment.appointment_date == data.appointment_date,
        Appointment.shift == data.shift,
        Appointment.status != "لغو شده"
    ).first()
    if conflict:
        raise HTTPException(400, "این بیمار در این تاریخ و شیفت قبلاً نوبت دارد")

    appointment = Appointment(
        patient_id=patient.id,
        patient_treatment_id=data.treatment_id,
        appointment_date=data.appointment_date,
        shift=data.shift,
        status="برنامه‌ریزی شده"
    )
    db.add(appointment)
    db.commit()
    db.refresh(appointment)

    log_action(db=db, request=request, action_type="create_appointment", entity_type="Appointment", entity_id=str(appointment.id))
    return AppointmentResponse(
        id=appointment.id,
        patient_id=appointment.patient_id,
        patient_national_id=patient.national_id,
        patient_full_name=f"{patient.first_name} {patient.last_name}",
        treatment_id=appointment.patient_treatment_id,
        appointment_date=appointment.appointment_date,
        shift=appointment.shift,
        status=appointment.status,
        created_at=appointment.created_at
    )


# 2. لیست نوبت‌ها (با فیلتر تاریخ و شیفت)
@router.get("/", response_model=List[AppointmentResponse])
def list_appointments(
    date_filter: Optional[date] = None,
    shift: Optional[str] = None,
    db: Session = Depends(get_db),
    request: Request = None
):
    query = db.query(Appointment)
    if date_filter:
        query = query.filter(Appointment.appointment_date == date_filter)
    if shift:
        query = query.filter(Appointment.shift == shift)
    query = query.order_by(Appointment.appointment_date, Appointment.shift)

    appointments = query.all()
    result = []
    for a in appointments:
        patient = db.query(Patient).filter(Patient.id == a.patient_id).first()
        result.append(AppointmentResponse(
            id=a.id,
            patient_id=a.patient_id,
            patient_national_id=patient.national_id,
            patient_full_name=f"{patient.first_name} {patient.last_name}",
            treatment_id=a.patient_treatment_id,
            appointment_date=a.appointment_date,
            shift=a.shift,
            status=a.status,
            created_at=a.created_at
        ))
    log_action(db=db, request=request, action_type="list_appointments", entity_type="Appointment")
    return result


# 3. جزئیات نوبت
@router.get("/{appointment_id}", response_model=AppointmentResponse)
def get_appointment(appointment_id: UUID, db: Session = Depends(get_db), request: Request = None):
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(404, "نوبت یافت نشد")

    patient = db.query(Patient).filter(Patient.id == appointment.patient_id).first()
    log_action(db=db, request=request, action_type="get_appointment", entity_type="Appointment", entity_id=str(appointment_id))
    return AppointmentResponse(
        id=appointment.id,
        patient_id=appointment.patient_id,
        patient_national_id=patient.national_id,
        patient_full_name=f"{patient.first_name} {patient.last_name}",
        treatment_id=appointment.patient_treatment_id,
        appointment_date=appointment.appointment_date,
        shift=appointment.shift,
        status=appointment.status,
        created_at=appointment.created_at
    )


# 4. ویرایش یا لغو نوبت
@router.put("/{appointment_id}", response_model=AppointmentResponse)
def update_appointment(
    appointment_id: UUID,
    data: AppointmentUpdate,
    db: Session = Depends(get_db),
    request: Request = None
):
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(404, "نوبت یافت نشد")

    if data.status:
        appointment.status = data.status
    if data.treatment_id:
        appointment.patient_treatment_id = data.treatment_id
    if data.appointment_date and data.shift:
        # چک تداخل جدید
        conflict = db.query(Appointment).filter(
            Appointment.patient_id == appointment.patient_id,
            Appointment.appointment_date == data.appointment_date,
            Appointment.shift == data.shift,
            Appointment.id != appointment_id,
            Appointment.status != "لغو شده"
        ).first()
        if conflict:
            raise HTTPException(400, "تداخل نوبت در تاریخ و شیفت جدید")
        appointment.appointment_date = data.appointment_date
        appointment.shift = data.shift

    db.commit()
    db.refresh(appointment)
    patient = db.query(Patient).filter(Patient.id == appointment.patient_id).first()

    log_action(db=db, request=request, action_type="update_appointment", entity_type="Appointment", entity_id=str(appointment_id))
    return AppointmentResponse(
        id=appointment.id,
        patient_id=appointment.patient_id,
        patient_national_id=patient.national_id,
        patient_full_name=f"{patient.first_name} {patient.last_name}",
        treatment_id=appointment.patient_treatment_id,
        appointment_date=appointment.appointment_date,
        shift=appointment.shift,
        status=appointment.status,
        created_at=appointment.created_at
    )


# 5. حذف نوبت (فقط اگر لغو نشده باشه)
@router.delete("/{appointment_id}")
def delete_appointment(appointment_id: UUID, db: Session = Depends(get_db), request: Request = None):
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(404, "نوبت یافت نشد")
    if appointment.status == "انجام شده":
        raise HTTPException(400, "نوبت انجام شده قابل حذف نیست")

    db.delete(appointment)
    db.commit()

    log_action(db=db, request=request, action_type="delete_appointment", entity_type="Appointment", entity_id=str(appointment_id))
    return {"message": "نوبت با موفقیت حذف شد"}