from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import hashlib
import secrets

from app.db.session import get_db
from app.db.models import User

# ============================================================
# auth.py
# Endpoint autentikasi mahasiswa:
#   POST /api/v1/auth/register  → daftar akun baru
#   POST /api/v1/auth/login     → login, dapat token sesi
# ============================================================

router = APIRouter()


# ── Helper: hash password ────────────────────────────────────
def hash_password(password: str) -> str:
    """Hash password menggunakan SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(plain: str, hashed: str) -> bool:
    """Verifikasi password plain dengan hash tersimpan."""
    return hash_password(plain) == hashed


def generate_token() -> str:
    """Generate token sesi acak 32 karakter."""
    return secrets.token_hex(32)


# ── Penyimpanan token sesi sementara (in-memory) ─────────────
# Format: { token: user_id }
# Catatan: akan hilang saat server restart
# Untuk production gunakan Redis atau JWT
_active_sessions: dict = {}


def get_current_user(token: str, db: Session) -> User:
    """
    Validasi token dan kembalikan user yang sedang login.
    Digunakan sebagai dependency di endpoint yang butuh auth.
    """
    user_id = _active_sessions.get(token)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token tidak valid atau sesi sudah berakhir. Silakan login kembali."
        )
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User tidak ditemukan."
        )
    return user


# ── Schema ───────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    username: str = Field(
        ..., min_length=3, max_length=50,
        description="Username unik mahasiswa",
        examples=["mahasiswa01"]
    )
    password: str = Field(
        ..., min_length=6, max_length=100,
        description="Password minimal 6 karakter",
        examples=["password123"]
    )


class RegisterResponse(BaseModel):
    message:  str
    username: str


class LoginRequest(BaseModel):
    username: str = Field(..., examples=["mahasiswa01"])
    password: str = Field(..., examples=["password123"])


class LoginResponse(BaseModel):
    message:  str
    token:    str
    username: str


class LogoutResponse(BaseModel):
    message: str


# ── Endpoints ────────────────────────────────────────────────

@router.post(
    "/register",
    response_model=RegisterResponse,
    summary="Daftar Akun Mahasiswa",
    status_code=status.HTTP_201_CREATED,
)
def register(request: RegisterRequest, db: Session = Depends(get_db)):
    """
    Mendaftarkan akun mahasiswa baru.
    Username harus unik — tidak boleh sama dengan yang sudah ada.
    """
    try:
        user = User(
            username=request.username,
            password=hash_password(request.password),
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        return RegisterResponse(
            message=f"Akun berhasil dibuat. Silakan login.",
            username=user.username,
        )

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Username '{request.username}' sudah digunakan. Pilih username lain."
        )


@router.post(
    "/login",
    response_model=LoginResponse,
    summary="Login Mahasiswa",
    status_code=status.HTTP_200_OK,
)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    Login dengan username dan password.
    Mengembalikan token sesi yang digunakan untuk
    mengakses endpoint yang membutuhkan autentikasi.

    **Simpan token ini** dan sertakan di header setiap request:
    ```
    token: <isi_token_di_sini>
    ```
    """
    user = db.query(User).filter(User.username == request.username).first()

    if not user or not verify_password(request.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username atau password salah."
        )

    token = generate_token()
    _active_sessions[token] = user.id

    return LoginResponse(
        message="Login berhasil.",
        token=token,
        username=user.username,
    )


@router.post(
    "/logout",
    response_model=LogoutResponse,
    summary="Logout Mahasiswa",
    status_code=status.HTTP_200_OK,
)
def logout(token: str, db: Session = Depends(get_db)):
    """
    Logout dan hapus token sesi aktif.
    """
    if token in _active_sessions:
        del _active_sessions[token]
        return LogoutResponse(message="Logout berhasil.")

    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Token tidak ditemukan atau sudah logout."
    )