from sqlalchemy import (
    Column, Integer, String, Float,
    Boolean, DateTime, ForeignKey, Text
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base

# ============================================================
# models.py
# Mendefinisikan skema 2 tabel database:
#   1. users — data akun mahasiswa
#   2. tasks — data tugas beserta hasil prediksi NLP
# ============================================================


class User(Base):
    """
    Tabel: users
    Menyimpan data akun mahasiswa yang terdaftar.
    """
    __tablename__ = "users"

    id         = Column(Integer, primary_key=True, index=True)
    username   = Column(String(50), unique=True, nullable=False, index=True)
    password   = Column(String(255), nullable=False)   # disimpan dalam bentuk hash
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relasi: satu user bisa punya banyak task
    tasks = relationship("Task", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User id={self.id} username={self.username}>"


class Task(Base):
    """
    Tabel: tasks
    Menyimpan deskripsi tugas mahasiswa beserta
    hasil prediksi NLP (kategori & prioritas).
    """
    __tablename__ = "tasks"

    id          = Column(Integer, primary_key=True, index=True)
    user_id     = Column(Integer, ForeignKey("users.id"), nullable=False)

    # ── Input dari pengguna ──────────────────────────────────
    deskripsi   = Column(Text, nullable=False)

    # ── Hasil prediksi NLP ───────────────────────────────────
    # Tugas Kuliah | Praktikum | Ujian | Organisasi
    kategori    = Column(String(50), nullable=False)
    # Tinggi | Sedang | Rendah
    prioritas   = Column(String(20), nullable=False)
    # Tingkat keyakinan model (0.0 - 1.0)
    confidence_kategori  = Column(Float, nullable=False, default=0.0)
    confidence_prioritas = Column(Float, nullable=False, default=0.0)

    # ── Status penyelesaian task ─────────────────────────────
    # False = belum selesai, True = sudah selesai
    is_done     = Column(Boolean, default=False, nullable=False)

    # ── Timestamp ────────────────────────────────────────────
    created_at  = Column(DateTime(timezone=True), server_default=func.now())
    updated_at  = Column(DateTime(timezone=True), onupdate=func.now())

    # Relasi balik ke user
    user = relationship("User", back_populates="tasks")

    def __repr__(self):
        return (f"<Task id={self.id} "
                f"kategori={self.kategori} "
                f"prioritas={self.prioritas} "
                f"is_done={self.is_done}>")