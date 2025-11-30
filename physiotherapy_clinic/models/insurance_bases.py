# models/insurance_bases.py
import uuid
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text, Boolean, Date, DECIMAL, JSON, func, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from database import Base

class InsuranceBase(Base):
    __tablename__ = "insurance_bases"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    short_name = Column(String(30))
    requires_tracking_code = Column(Boolean, default=True)
    active = Column(Boolean, default=True)