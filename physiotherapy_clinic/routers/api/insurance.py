# routers/api/insurance.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models
from schemas.insurance import (
    InsuranceBaseCreate, InsuranceBaseResponse,
    InsuranceSuppCreate, InsuranceSuppResponse
)
from uuid import UUID
from typing import List

router = APIRouter()

# بیمه‌های پایه
@router.get("/bases/")
def get_bases(db: Session = Depends(get_db)):
    try:
        return db.query(models.InsuranceBase).filter(models.InsuranceBase.active == True).all()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"خطا در دیتابیس: {str(e)}")

@router.post("/bases/", response_model=InsuranceBaseResponse)
def create_base(ins: InsuranceBaseCreate, db: Session = Depends(get_db)):
    db_ins = models.InsuranceBase(**ins.dict())
    db.add(db_ins)
    db.commit()
    db.refresh(db_ins)
    return db_ins

@router.put("/bases/{id}", response_model=InsuranceBaseResponse)
def update_base(id: int, ins: InsuranceBaseCreate, db: Session = Depends(get_db)):
    db_ins = db.query(models.InsuranceBase).filter(models.InsuranceBase.id == id).first()
    if not db_ins:
        raise HTTPException(404, "بیمه پایه یافت نشد")
    for key, value in ins.dict().items():
        setattr(db_ins, key, value)
    db.commit()
    return db_ins

@router.delete("/bases/{id}")
def delete_base(id: int, db: Session = Depends(get_db)):
    db_ins = db.query(models.InsuranceBase).filter(models.InsuranceBase.id == id).first()
    if not db_ins:
        raise HTTPException(404, "بیمه پایه یافت نشد")
    db_ins.active = False
    db.commit()
    return {"message": "بیمه پایه غیرفعال شد"}


# بیمه‌های تکمیلی
@router.get("/supplementaries/", response_model=List[InsuranceSuppResponse])
def get_supps(db: Session = Depends(get_db)):
    return db.query(models.InsuranceSupplementary).filter(models.InsuranceSupplementary.active == True).all()

@router.post("/supplementaries/", response_model=InsuranceSuppResponse)
def create_supp(ins: InsuranceSuppCreate, db: Session = Depends(get_db)):
    db_ins = models.InsuranceSupplementary(**ins.dict())
    db.add(db_ins)
    db.commit()
    db.refresh(db_ins)
    return db_ins

@router.put("/supplementaries/{id}", response_model=InsuranceSuppResponse)
def update_supp(id: UUID, ins: InsuranceSuppCreate, db: Session = Depends(get_db)):
    db_ins = db.query(models.InsuranceSupplementary).filter(models.InsuranceSupplementary.id == id).first()
    if not db_ins:
        raise HTTPException(404, "بیمه تکمیلی یافت نشد")
    for key, value in ins.dict().items():
        setattr(db_ins, key, value)
    db.commit()
    return db_ins

@router.delete("/supplementaries/{id}")
def delete_supp(id: UUID, db: Session = Depends(get_db)):
    db_ins = db.query(models.InsuranceSupplementary).filter(models.InsuranceSupplementary.id == id).first()
    if not db_ins:
        raise HTTPException(404, "بیمه تکمیلی یافت نشد")
    db_ins.active = False
    db.commit()
    return {"message": "بیمه تکمیلی غیرفعال شد"}