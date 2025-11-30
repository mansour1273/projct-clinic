# routers/api/attachment.py - آپلود و مدیریت فایل‌ها
from fastapi import APIRouter, Depends, File, UploadFile, HTTPException, Request, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from database import get_db
from models.attachments import Attachment
from models.patients import Patient
from core.audit import log_action
from pydantic import BaseModel
from uuid import UUID, uuid4
from typing import List
import os
import shutil

router = APIRouter(prefix="/api/attachments", tags=["Attachments"])

# پوشه آپلود
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ====================== Schemas ======================
class AttachmentResponse(BaseModel):
    id: UUID
    patient_national_id: str
    patient_full_name: str
    file_name: str
    file_path: str
    file_type: str
    uploaded_at: str

    class Config:
        from_attributes = True


# 1. آپلود فایل (نسخه، MRI، عکس و ...)
@router.post("/upload", response_model=AttachmentResponse)
async def upload_attachment(
    national_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    request: Request = None
):
    # پیدا کردن بیمار
    patient = db.query(Patient).filter(Patient.national_id == national_id).first()
    if not patient:
        raise HTTPException(404, "بیمار یافت نشد")

    # ذخیره فایل
    file_extension = file.filename.split(".")[-1]
    unique_filename = f"{uuid4()}.{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # ذخیره در دیتابیس
    attachment = Attachment(
        patient_id=patient.id,
        patient_treatment_id=None,  # بعداً می‌تونی به درمان وصل کنی
        file_name=file.filename,
        file_path=file_path,
        file_type=file.content_type or "application/octet-stream"
    )
    db.add(attachment)
    db.commit()
    db.refresh(attachment)

    log_action(db=db, request=request, action_type="upload_attachment", entity_type="Attachment", entity_id=str(attachment.id))
    return AttachmentResponse(
        id=attachment.id,
        patient_national_id=patient.national_id,
        patient_full_name=f"{patient.first_name} {patient.last_name}",
        file_name=attachment.file_name,
        file_path=attachment.file_path,
        file_type=attachment.file_type,
        uploaded_at=attachment.uploaded_at
    )


# 2. لیست فایل‌های یک بیمار
@router.get("/patient/{national_id}", response_model=List[AttachmentResponse])
def list_patient_attachments(
    national_id: str,
    db: Session = Depends(get_db),
    request: Request = None
):
    patient = db.query(Patient).filter(Patient.national_id == national_id).first()
    if not patient:
        raise HTTPException(404, "بیمار یافت نشد")

    attachments = db.query(Attachment).filter(Attachment.patient_id == patient.id).all()
    result = []
    for att in attachments:
        result.append(AttachmentResponse(
            id=att.id,
            patient_national_id=patient.national_id,
            patient_full_name=f"{patient.first_name} {patient.last_name}",
            file_name=att.file_name,
            file_path=att.file_path,
            file_type=att.file_type,
            uploaded_at=att.uploaded_at
        ))

    log_action(db=db, request=request, action_type="list_attachments", entity_type="Attachment")
    return result


# 3. دانلود فایل
@router.get("/download/{attachment_id}")
def download_file(attachment_id: UUID, db: Session = Depends(get_db), request: Request = None):
    attachment = db.query(Attachment).filter(Attachment.id == attachment_id).first()
    if not attachment:
        raise HTTPException(404, "فایل یافت نشد")
    if not os.path.exists(attachment.file_path):
        raise HTTPException(404, "فایل در سرور موجود نیست")

    log_action(db=db, request=request, action_type="download_attachment", entity_type="Attachment", entity_id=str(attachment_id))
    return FileResponse(
        path=attachment.file_path,
        filename=attachment.file_name,
        media_type=attachment.file_type
    )


# 4. حذف فایل
@router.delete("/{attachment_id}")
def delete_attachment(attachment_id: UUID, db: Session = Depends(get_db), request: Request = None):
    attachment = db.query(Attachment).filter(Attachment.id == attachment_id).first()
    if not attachment:
        raise HTTPException(404, "فایل یافت نشد")

    # حذف فایل از دیسک
    if os.path.exists(attachment.file_path):
        os.remove(attachment.file_path)

    db.delete(attachment)
    db.commit()

    log_action(db=db, request=request, action_type="delete_attachment", entity_type="Attachment", entity_id=str(attachment_id))
    return {"message": "فایل با موفقیت حذف شد"}