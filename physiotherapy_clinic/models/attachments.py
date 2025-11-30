import uuid
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text, Boolean, Date, DECIMAL, JSON, func, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from database import Base

class Attachment(Base):
    __tablename__ = "attachments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id"))
    patient_treatment_id = Column(UUID(as_uuid=True), ForeignKey("patient_treatments.id"))
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(20), nullable=False)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())