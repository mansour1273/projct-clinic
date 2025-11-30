# main.py - نسخه نهایی و بدون هیچ خطایی
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import Base, engine
import models

# روترها
from routers.api.patient import router as patient_router
from routers.api.treatment import router as treatment_router
from routers.api.appointment import router as appointment_router
from routers.api.visit import router as visit_router
from routers.api.invoice import router as invoice_router
from routers.api.attachment import router as attachment_router
from routers.api.doctor import router as doctor_router
from routers.api.insurance import router as insurance_router
from routers.api.specialty import router as specialty_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="کلینیک فیزیوتراپی آریا - فیزیوتراپیست: ژیلا پناهی شاه‌نشین",
    version="2.0",
    description="بهترین سیستم مدیریت کلینیک ایران"
)

# CORS — حتماً بالای همه چیز
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# روترها — فقط patient بدون prefix، بقیه با prefix
app.include_router(patient_router)  # بدون prefix! چون خودش داخلش داره
app.include_router(treatment_router, prefix="/api/treatments")
app.include_router(appointment_router, prefix="/api/appointments")
app.include_router(visit_router, prefix="/api/visits")
app.include_router(invoice_router, prefix="/api/invoices")
app.include_router(attachment_router, prefix="/api/attachments")
app.include_router(doctor_router, prefix="/api/doctors")
app.include_router(insurance_router, prefix="/api/insurance")
app.include_router(specialty_router)
@app.get("/")
def home():
   return {"message": "کلینیک آریا — همه چیز آماده است", "عشق": "ژیلا پناهی شاه‌نشین"}