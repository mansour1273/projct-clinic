# models/insurance_supplementaries.py
import uuid
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text, Boolean, Date, DECIMAL, JSON, func, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from database import Base

class InsuranceSupplementary(Base):
    __tablename__ = "insurance_supplementaries"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    short_name = Column(String(30))
    default_franchise = Column(DECIMAL(5,2), default=10.00)
    active = Column(Boolean, default=True)