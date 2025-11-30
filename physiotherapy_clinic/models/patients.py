# models/patients.py - نسخه نهایی، تمیز و بدون هیچ خطایی
from sqlalchemy import Column, String, Text, ForeignKey, JSON, DateTime, func, Integer, DECIMAL
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from database import Base


class Patient(Base):
    __tablename__ = "patients"
    __table_args__ = {'extend_existing': True}

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    national_id = Column(String(10), unique=True, nullable=False, index=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(70), nullable=False)
    phone = Column(String(11), nullable=False)
    address = Column(Text)

    # بیمه پایه: Integer (چون جدول insurance_bases از SERIAL استفاده می‌کنه)
    insurance_base_id = Column(Integer, ForeignKey("insurance_bases.id"), nullable=False)

    # بیمه تکمیلی: UUID
    insurance_supplementary_id = Column(UUID(as_uuid=True), ForeignKey("insurance_supplementaries.id"), nullable=True)

    supplementary_franchise = Column(DECIMAL(5, 2), default=0.00, nullable=True)
    tracking_code = Column(String(30), nullable=True)
    preferred_shift = Column(String(10), default="صبح")
    default_limbs = Column(JSON, default=list)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # روابط
    treatments = relationship("PatientTreatment", back_populates="patient")
    appointments = relationship("Appointment", back_populates="patient")
    invoices = relationship("Invoice", back_populates="patient")