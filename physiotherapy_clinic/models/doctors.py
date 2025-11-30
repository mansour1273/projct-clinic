# models/doctor.py
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Doctor(Base):
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    phone = Column(String(20), nullable=True)
    address = Column(String(200), nullable=True)

    # این خط الزامی: ستون واقعی در دیتابیس
    specialty_id = Column(Integer, ForeignKey("specialties.id"), nullable=False)

    # رابطه — فقط برای کوئری، نه برای ساخت آبجکت
    specialty = relationship("Specialty", back_populates="doctors")