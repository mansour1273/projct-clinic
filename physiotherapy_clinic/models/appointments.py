# models/appointments.py
import uuid
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text, Boolean, Date, DECIMAL, JSON, func, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from database import Base

class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False)
    patient_treatment_id = Column(UUID(as_uuid=True), ForeignKey("patient_treatments.id"))
    appointment_date = Column(Date, nullable=False)
    shift = Column(String(10), nullable=False)  # صبح / بعدازظهر
    status = Column(String(20), default="برنامه‌ریزی شده")
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    patient = relationship("Patient", back_populates="appointments")
    treatment = relationship("PatientTreatment")

    __table_args__ = (
        UniqueConstraint('patient_id', 'appointment_date', 'shift', name='unique_patient_shift_date'),
    )