from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from app.core.nlp_inference import predict, get_model_classes

# ============================================================
# endpoints.py
# Mendefinisikan semua route REST API versi 1 (/api/v1/...)
#
# Route yang tersedia:
#   POST /api/v1/predict       → klasifikasi teks tugas
#   GET  /api/v1/health        → cek status API & model
#   GET  /api/v1/model-info    → info kelas yang dikenali model
# ============================================================

router = APIRouter()


# ── Schema Request & Response ────────────────────────────────

class PredictRequest(BaseModel):
    text: str = Field(
        ...,
        min_length=5,
        max_length=500,
        description="Deskripsi tugas dalam bahasa Indonesia",
        examples=["Laporan akhir Pemrograman Web harus dikumpulkan Jumat ini"]
    )


class PredictResponse(BaseModel):
    text_original:          str
    text_cleaned:           str
    kategori:               str
    prioritas:              str
    confidence_kategori:    float
    confidence_prioritas:   float


class HealthResponse(BaseModel):
    status:  str
    message: str


class ModelInfoResponse(BaseModel):
    kategori:  list[str]
    prioritas: list[str]


# ── Endpoints ────────────────────────────────────────────────

@router.post(
    "/predict",
    response_model=PredictResponse,
    summary="Klasifikasi Teks Tugas",
    description=(
        "Menerima deskripsi tugas mahasiswa dalam bahasa Indonesia, "
        "mengembalikan kategori tugas dan tingkat prioritasnya secara otomatis."
    ),
    status_code=status.HTTP_200_OK,
)
def predict_task(request: PredictRequest):
    """
    **Contoh request:**
    ```json
    {
        "text": "UTS Kalkulus minggu depan, belum sempat belajar sama sekali"
    }
    ```

    **Contoh response:**
    ```json
    {
        "text_original": "UTS Kalkulus minggu depan, belum sempat belajar sama sekali",
        "text_cleaned": "uts kalkulus minggu ajar",
        "kategori": "Ujian",
        "prioritas": "Sedang",
        "confidence_kategori": 0.9821,
        "confidence_prioritas": 0.8743
    }
    ```
    """
    try:
        result = predict(request.text)
        return PredictResponse(**result)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Terjadi kesalahan pada model: {str(e)}"
        )


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health Check",
    description="Mengecek apakah API dan model NLP berjalan dengan baik.",
    status_code=status.HTTP_200_OK,
)
def health_check():
    """
    Digunakan untuk memastikan server dan model aktif.
    Cocok untuk monitoring atau pengecekan awal sebelum
    mengirim request prediksi.
    """
    try:
        # Uji prediksi singkat untuk memastikan model berfungsi
        predict("tes sistem ujian minggu depan")
        return HealthResponse(
            status="ok",
            message="API dan model NLP berjalan normal."
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Model tidak dapat digunakan: {str(e)}"
        )


@router.get(
    "/model-info",
    response_model=ModelInfoResponse,
    summary="Informasi Kelas Model",
    description="Menampilkan daftar kategori dan prioritas yang dikenali model NLP.",
    status_code=status.HTTP_200_OK,
)
def model_info():
    """
    Mengembalikan daftar label yang dapat diprediksi model:
    - **kategori**: Tugas Kuliah, Praktikum, Ujian, Organisasi
    - **prioritas**: Tinggi, Sedang, Rendah
    """
    try:
        return ModelInfoResponse(**get_model_classes())
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )