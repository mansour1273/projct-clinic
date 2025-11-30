# models/invoices.py
import uuid
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text, Boolean, Date, DECIMAL, JSON, func, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from database import Base

class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False)
    patient_treatment_id = Column(UUID(as_uuid=True), ForeignKey("patient_treatments.id"))
    invoice_date = Column(Date, nullable=False, default=func.current_date())
    total_amount = Column(DECIMAL(12, 0), nullable=False)
    paid_amount = Column(DECIMAL(12, 0), default=0)
    payment_method = Column(String(10), nullable=False)  # نقد، کارت، بیمه
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    patient = relationship("Patient", back_populates="invoices")