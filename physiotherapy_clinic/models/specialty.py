# models/specialty.py
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from database import Base

class Specialty(Base):
    __tablename__ = "specialties"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)

    # رابطه دوطرفه — حتماً باشه
    doctors = relationship("Doctor", back_populates="specialty")