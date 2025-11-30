# routers/api/invoice.py - CRUD کامل برای Invoice
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from database import get_db
from models.invoices import Invoice
from models.patient_treatments import PatientTreatment
from models.patient_treatment_limbs import PatientTreatmentLimb
from models.patients import Patient
from core.audit import log_action
from pydantic import BaseModel
from uuid import UUID
from typing import Optional, List
from datetime import date

router = APIRouter(prefix="/api/invoices", tags=["Invoices"])

# ====================== Schemas ======================
class InvoiceCreate(BaseModel):
    treatment_id: UUID
    total_amount: int                    # به ریال
    paid_amount: int = 0                 # مبلغ دریافت شده
    payment_method: str                  # نقدی، کارت، بیمه، ترکیبی
    notes: Optional[str] = None

class InvoiceResponse(BaseModel):
    id: UUID
    patient_national_id: str
    patient_full_name: str
    treatment_id: UUID
    invoice_date: date
    total_amount: int
    paid_amount: int
    remaining_amount: int
    payment_method: str
    notes: Optional[str]

    class Config:
        from_attributes = True


# ====================== CRUD ======================

# 1. صدور فاکتور جدید
@router.post("/create", response_model=InvoiceResponse, status_code=status.HTTP_201_CREATED)
def create_invoice(
    data: InvoiceCreate,
    db: Session = Depends(get_db),
    request: Request = None
):
    treatment = db.query(PatientTreatment).filter(PatientTreatment.id == data.treatment_id).first()
    if not treatment:
        raise HTTPException(404, "درمان یافت نشد")

    patient = db.query(Patient).filter(Patient.id == treatment.patient_id).first()

    invoice = Invoice(
        patient_id=treatment.patient_id,
        patient_treatment_id=treatment.id,
        invoice_date=date.today(),
        total_amount=data.total_amount,
        paid_amount=data.paid_amount,
        payment_method=data.payment_method,
        notes=data.notes
    )
    db.add(invoice)
    db.commit()
    db.refresh(invoice)

    log_action(db=db, request=request, action_type="create_invoice", entity_type="Invoice", entity_id=str(invoice.id))
    return InvoiceResponse(
        id=invoice.id,
        patient_national_id=patient.national_id,
        patient_full_name=f"{patient.first_name} {patient.last_name}",
        treatment_id=invoice.patient_treatment_id,
        invoice_date=invoice.invoice_date,
        total_amount=invoice.total_amount,
        paid_amount=invoice.paid_amount,
        remaining_amount=invoice.total_amount - invoice.paid_amount,
        payment_method=invoice.payment_method,
        notes=invoice.notes
    )


# 2. لیست فاکتورها (با فیلتر بیمار یا تاریخ)
@router.get("/", response_model=List[InvoiceResponse])
def list_invoices(
    national_id: Optional[str] = None,
    db: Session = Depends(get_db),
    request: Request = None
):
    query = db.query(Invoice).join(PatientTreatment).join(Patient)
    if national_id:
        query = query.filter(Patient.national_id == national_id)

    invoices = query.order_by(Invoice.invoice_date.desc()).all()
    result = []
    for inv in invoices:
        patient = db.query(Patient).filter(Patient.id == inv.patient_id).first()
        result.append(InvoiceResponse(
            id=inv.id,
            patient_national_id=patient.national_id,
            patient_full_name=f"{patient.first_name} {patient.last_name}",
            treatment_id=inv.patient_treatment_id,
            invoice_date=inv.invoice_date,
            total_amount=inv.total_amount,
            paid_amount=inv.paid_amount,
            remaining_amount=inv.total_amount - inv.paid_amount,
            payment_method=inv.payment_method,
            notes=inv.notes
        ))
    log_action(db=db, request=request, action_type="list_invoices", entity_type="Invoice")
    return result


# 3. جزئیات فاکتور
@router.get("/{invoice_id}", response_model=InvoiceResponse)
def get_invoice(invoice_id: UUID, db: Session = Depends(get_db), request: Request = None):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(404, "فاکتور یافت نشد")

    patient = db.query(Patient).filter(Patient.id == invoice.patient_id).first()
    log_action(db=db, request=request, action_type="get_invoice", entity_type="Invoice", entity_id=str(invoice_id))
    return InvoiceResponse(
        id=invoice.id,
        patient_national_id=patient.national_id,
        patient_full_name=f"{patient.first_name} {patient.last_name}",
        treatment_id=invoice.patient_treatment_id,
        invoice_date=invoice.invoice_date,
        total_amount=invoice.total_amount,
        paid_amount=invoice.paid_amount,
        remaining_amount=invoice.total_amount - invoice.paid_amount,
        payment_method=invoice.payment_method,
        notes=invoice.notes
    )


# 4. دریافت وجه (پرداخت بخشی یا کامل)
@router.put("/{invoice_id}/pay", response_model=InvoiceResponse)
def pay_invoice(
    invoice_id: UUID,
    paid_amount: int,
    db: Session = Depends(get_db),
    request: Request = None
):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(404, "فاکتور یافت نشد")

    new_paid = invoice.paid_amount + paid_amount
    if new_paid > invoice.total_amount:
        raise HTTPException(400, "مبلغ پرداختی بیشتر از کل فاکتور است")

    invoice.paid_amount = new_paid
    db.commit()
    db.refresh(invoice)

    patient = db.query(Patient).filter(Patient.id == invoice.patient_id).first()
    log_action(db=db, request=request, action_type="pay_invoice", entity_type="Invoice", entity_id=str(invoice_id))
    return InvoiceResponse(
        id=invoice.id,
        patient_national_id=patient.national_id,
        patient_full_name=f"{patient.first_name} {patient.last_name}",
        treatment_id=invoice.patient_treatment_id,
        invoice_date=invoice.invoice_date,
        total_amount=invoice.total_amount,
        paid_amount=invoice.paid_amount,
        remaining_amount=invoice.total_amount - invoice.paid_amount,
        payment_method=invoice.payment_method,
        notes=invoice.notes
    )