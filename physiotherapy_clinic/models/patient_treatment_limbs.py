# models/patient_treatment_limbs.py
import uuid
from sqlalchemy import Column, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from database import Base

class PatientTreatmentLimb(Base):
    __tablename__ = "patient_treatment_limbs"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_treatment_id = Column(UUID(as_uuid=True), ForeignKey("patient_treatments.id"), nullable=False)
    limb_id = Column(UUID(as_uuid=True), ForeignKey("limbs.id"), nullable=False)

    __table_args__ = (UniqueConstraint('patient_treatment_id', 'limb_id', name='unique_treatment_limb'),)