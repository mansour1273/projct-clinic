# models/patient_treatments.py
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from database import Base
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text, func
from sqlalchemy.orm import relationship

class PatientTreatment(Base):
    __tablename__ = "patient_treatments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False)
    doctor_id = Column(UUID(as_uuid=True), ForeignKey("doctors.id"), nullable=False)
    treatment_type = Column(String(20), nullable=False)
    sessions_prescribed = Column(Integer, nullable=False)
    sessions_done = Column(Integer, default=0)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    patient = relationship("Patient", back_populates="treatments")
    doctor = relationship("Doctor")
    limbs = relationship("Limb", secondary="patient_treatment_limbs")
    visits = relationship("Visit", back_populates="treatment")