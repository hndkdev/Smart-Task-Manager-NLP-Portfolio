from fastapi import APIRouter, HTTPException, Depends, Header, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from typing import Optional
import re

from app.db.session import get_db
from app.db.models import Task, User
from app.core.nlp_inference import predict
from app.api.v1.auth import get_current_user

# ============================================================
# tasks.py
# Endpoint manajemen tugas mahasiswa:
#   POST   /api/v1/tasks          → tambah task + prediksi NLP
#   GET    /api/v1/tasks          → ambil semua task milik user
#   GET    /api/v1/tasks/{id}     → detail satu task
#   PATCH  /api/v1/tasks/{id}     → tandai selesai / belum
#   DELETE /api/v1/tasks/{id}     → hapus task
# ============================================================

router = APIRouter()


# ── Helper: ambil user dari header token ────────────────────
def get_user_from_token(
    token: str = Header(..., description="Token sesi dari hasil login"),
    db: Session = Depends(get_db)
) -> User:
    return get_current_user(token, db)


# ── Schema ───────────────────────────────────────────────────

class TaskCreate(BaseModel):
    deskripsi: str = Field(
        ..., min_length=5, max_length=500,
        description="Deskripsi tugas dalam bahasa Indonesia",
        examples=["Laporan akhir Pemrograman Web dikumpulkan Jumat ini"]
    )


class TaskResponse(BaseModel):
    id:                   int
    deskripsi:            str
    kategori:             str
    prioritas:            str
    confidence_kategori:  float
    confidence_prioritas: float
    is_done:              bool
    created_at:           str

    class Config:
        from_attributes = True


class TaskUpdateStatus(BaseModel):
    is_done: bool = Field(..., description="True = selesai, False = belum selesai")


class TaskListResponse(BaseModel):
    total:  int
    tasks:  list[TaskResponse]


# ── Endpoints ────────────────────────────────────────────────

@router.post(
    "",
    response_model=TaskResponse,
    summary="Tambah Task + Prediksi NLP",
    status_code=status.HTTP_201_CREATED,
)
def create_task(
    request: TaskCreate,
    user: User = Depends(get_user_from_token),
    db: Session = Depends(get_db),
):
    """
    Menerima deskripsi tugas, menjalankan prediksi NLP,
    lalu menyimpan hasilnya ke database.

    Header wajib:
    ```
    token: <token_dari_login>
    ```
    """
    try:
        result = predict(request.deskripsi)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )

    task = Task(
        user_id              = user.id,
        deskripsi            = request.deskripsi,
        kategori             = result["kategori"],
        prioritas            = result["prioritas"],
        confidence_kategori  = result["confidence_kategori"],
        confidence_prioritas = result["confidence_prioritas"],
        is_done              = False,
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    return _task_to_response(task)


@router.get(
    "",
    response_model=TaskListResponse,
    summary="Ambil Semua Task",
    status_code=status.HTTP_200_OK,
)
def get_tasks(
    user: User = Depends(get_user_from_token),
    db: Session = Depends(get_db),
    kategori:  Optional[str] = None,
    prioritas: Optional[str] = None,
    is_done:   Optional[bool] = None,
):
    """
    Mengambil semua task milik user yang sedang login.

    **Filter opsional (query parameter):**
    - `kategori` : Tugas Kuliah | Praktikum | Ujian | Organisasi
    - `prioritas`: Tinggi | Sedang | Rendah
    - `is_done`  : true | false
    """
    query = db.query(Task).filter(Task.user_id == user.id)

    if kategori:
        query = query.filter(Task.kategori == kategori)
    if prioritas:
        query = query.filter(Task.prioritas == prioritas)
    if is_done is not None:
        query = query.filter(Task.is_done == is_done)

    # Urutkan: prioritas Tinggi → Sedang → Rendah, lalu terbaru
    priority_order = {"Tinggi": 0, "Sedang": 1, "Rendah": 2}
    tasks = query.order_by(Task.created_at.desc()).all()
    tasks.sort(key=lambda t: priority_order.get(t.prioritas, 3))

    return TaskListResponse(
        total=len(tasks),
        tasks=[_task_to_response(t) for t in tasks],
    )


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Detail Satu Task",
    status_code=status.HTTP_200_OK,
)
def get_task(
    task_id: int,
    user: User = Depends(get_user_from_token),
    db: Session = Depends(get_db),
):
    task = _get_task_or_404(task_id, user.id, db)
    return _task_to_response(task)


@router.patch(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Tandai Task Selesai / Belum",
    status_code=status.HTTP_200_OK,
)
def update_task_status(
    task_id: int,
    request: TaskUpdateStatus,
    user: User = Depends(get_user_from_token),
    db: Session = Depends(get_db),
):
    """
    Mengubah status penyelesaian task.
    - `is_done: true`  → task selesai
    - `is_done: false` → task belum selesai
    """
    task = _get_task_or_404(task_id, user.id, db)
    task.is_done = request.is_done
    db.commit()
    db.refresh(task)
    return _task_to_response(task)


@router.delete(
    "/{task_id}",
    summary="Hapus Task",
    status_code=status.HTTP_200_OK,
)
def delete_task(
    task_id: int,
    user: User = Depends(get_user_from_token),
    db: Session = Depends(get_db),
):
    task = _get_task_or_404(task_id, user.id, db)
    db.delete(task)
    db.commit()
    return {"message": f"Task id={task_id} berhasil dihapus."}


# ── Helper internal ──────────────────────────────────────────

def _get_task_or_404(task_id: int, user_id: int, db: Session) -> Task:
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == user_id
    ).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task id={task_id} tidak ditemukan."
        )
    return task


def _task_to_response(task: Task) -> TaskResponse:
    return TaskResponse(
        id                   = task.id,
        deskripsi            = task.deskripsi,
        kategori             = task.kategori,
        prioritas            = task.prioritas,
        confidence_kategori  = task.confidence_kategori,
        confidence_prioritas = task.confidence_prioritas,
        is_done              = task.is_done,
        created_at           = str(task.created_at),
    )