import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# ============================================================
# session.py
# Bertanggung jawab:
#   1. Membuat koneksi ke database SQLite
#   2. Menyediakan session factory untuk operasi database
#   3. Menyediakan Base class untuk semua model tabel
# ============================================================

# ── Lokasi file database ─────────────────────────────────────
# File smart_task.db akan dibuat otomatis di folder backend/
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
DB_PATH  = os.path.join(BASE_DIR, "smart_task.db")

DATABASE_URL = f"sqlite:///{DB_PATH}"

# ── Engine — koneksi utama ke SQLite ────────────────────────
# check_same_thread=False diperlukan karena FastAPI
# menggunakan threading untuk menangani request
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,   # Ganti True untuk debug query SQL di terminal
)

# ── Session factory ──────────────────────────────────────────
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# ── Base class untuk semua model tabel ──────────────────────
Base = declarative_base()


# ── Dependency untuk FastAPI ─────────────────────────────────
def get_db():
    """
    Generator dependency yang digunakan di endpoints FastAPI.
    Memastikan session selalu ditutup setelah request selesai
    meskipun terjadi error.

    Cara pakai di endpoint:
        from app.db.session import get_db
        from sqlalchemy.orm import Session
        from fastapi import Depends

        @router.get("/contoh")
        def contoh(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()