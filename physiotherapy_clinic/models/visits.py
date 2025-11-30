# models/visits.py
import uuid
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text, Boolean, Date, DECIMAL, JSON, func, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from database import Base

class Visit(Base):
    __tablename__ = "visits"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_treatment_id = Column(UUID(as_uuid=True), ForeignKey("patient_treatments.id"), nullable=False)
    visit_date = Column(Date, nullable=False)
    shift = Column(String(10), nullable=False)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    treatment = relationship("PatientTreatment", back_populates="visits")