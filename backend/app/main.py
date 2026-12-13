from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.endpoints import router as nlp_router
from app.api.v1.auth import router as auth_router
from app.api.v1.tasks import router as tasks_router
from app.db.session import engine
from app.db import models

# ============================================================
# main.py — Entry point aplikasi FastAPI
# Jalankan: uvicorn app.main:app --reload
# Docs    : http://127.0.0.1:8000/docs
# ============================================================

# Buat semua tabel otomatis saat server pertama jalan
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Smart Task Manager — NLP API",
    description=(
        "REST API untuk klasifikasi otomatis tugas mahasiswa "
        "menggunakan Natural Language Processing (NLP) berbasis "
        "TF-IDF + SVM dengan preprocessing Sastrawi."
    ),
    version="1.0.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Daftarkan semua router
app.include_router(nlp_router,  prefix="/api/v1",        tags=["NLP Prediksi"])
app.include_router(auth_router, prefix="/api/v1/auth",   tags=["Autentikasi"])
app.include_router(tasks_router,prefix="/api/v1/tasks",  tags=["Manajemen Task"])


@app.get("/", tags=["Root"])
def root():
    return {
        "message": "Smart Task Manager NLP API",
        "version": "1.0.0",
        "docs":    "/docs",
        "health":  "/api/v1/health",
    }