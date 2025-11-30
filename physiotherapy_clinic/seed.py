# seed.py
from database import SessionLocal, engine
import models
from sqlalchemy import text

db = SessionLocal()

print("در حال اضافه کردن داده‌های اولیه...")

# ۱. دکتر مهران اعظمی (فقط یک بار)
if not db.query(models.Doctor).filter_by(first_name="مهران", last_name="اعظمی").first():
    doctor = models.Doctor(
        first_name="مهران",
        last_name="اعظمی",
        specialty="متخصص ارتوپدی فنی و جراحی زانو و شانه",
        is_active=True
    )
    db.add(doctor)
    print("دکتر مهران اعظمی اضافه شد")

# ۲. اعضا (پرکاربرد)
common_limbs = [
    "گردن", "شانه راست", "شانه چپ", "کمر", "زانو راست", "زانو چپ",
    "مچ دست راست", "مچ دست چپ", "قوزک پا راست", "قوزک پا چپ",
    "آرنج راست", "آرنج چپ", "لگن", "دست راست", "دست چپ"
]

for name in common_limbs:
    if not db.query(models.Limb).filter_by(name=name).first():
        db.add(models.Limb(name=name, is_common=True, active=True))

# ۳. بیمه‌های پایه
bases = [
    ("تأمین اجتماعی", True),
    ("بیمه سلامت" True),
    ("نیروهای مسلح", "ن.مسلح", True),
    ("بدون بیمه پایه", "بدون بیمه", False),
]

for name, short, req_code in bases:
    if not db.query(models.InsuranceBase).filter_by(name=name).first():
        db.add(models.InsuranceBase(
            name=name,
            short_name=short,
            requires_tracking_code=req_code,
            active=True
        ))

# ۴. بیمه‌های تکمیلی
supps = [
    ("سامان", "سامان", 10.00),
    ("SOS", "کمک‌رسان", 10.00),
    ("ما", "ما", 15.00),
    ("آسماری", "آسماری", 10.00),
    ("بدون بیمه تکمیلی", "بدون تکمیلی", 0.00),
]

for name, short, franchise in supps:
    if not db.query(models.InsuranceSupplementary).filter_by(name=name).first():
        db.add(models.InsuranceSupplementary(
            name=name,
            short_name=short,
            default_franchise=franchise,
            active=True
        ))

db.commit()
db.close()
print("تمام داده‌های اولیه با موفقیت اضافه شد!")
print("حالا می‌تونی بری سراغ APIها — کلینیکت آماده‌ست!")
