import os
import joblib
from app.core.preprocessing import clean_text

# ============================================================
# nlp_inference.py
# Bertanggung jawab:
#   1. Load model .pkl saat aplikasi pertama kali dijalankan
#   2. Menyediakan fungsi prediksi kategori & prioritas
#
# Model dimuat SEKALI saja (singleton) agar tidak reload
# setiap request — penting untuk performa REST API.
# ============================================================

BASE_DIR   = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
MODEL_DIR  = os.path.join(BASE_DIR, "models", "nlp_v1")

MODEL_KATEGORI_PATH  = os.path.join(MODEL_DIR, "model_kategori.pkl")
MODEL_PRIORITAS_PATH = os.path.join(MODEL_DIR, "model_prioritas.pkl")

# ── Load model saat modul pertama kali di-import ─────────────
try:
    _model_kategori  = joblib.load(MODEL_KATEGORI_PATH)
    _model_prioritas = joblib.load(MODEL_PRIORITAS_PATH)
    print("NLP models loaded:")
    print(f"   {MODEL_KATEGORI_PATH}")
    print(f"   {MODEL_PRIORITAS_PATH}")
except FileNotFoundError as e:
    raise RuntimeError(
        f"Model tidak ditemukan: {e}\n"
        f"   Jalankan dulu: python scripts/train_model.py"
    )


def predict(text: str) -> dict:
    """
    Menerima teks deskripsi tugas bahasa Indonesia,
    mengembalikan prediksi kategori dan prioritas beserta
    tingkat keyakinan (confidence) model.

    Args:
        text: Teks deskripsi tugas dari pengguna

    Returns:
        dict berisi:
          - text_original  : teks asli
          - text_cleaned   : teks setelah preprocessing
          - kategori       : Tugas Kuliah | Praktikum | Ujian | Organisasi
          - prioritas      : Tinggi | Sedang | Rendah
          - confidence_kategori  : float 0.0 - 1.0
          - confidence_prioritas : float 0.0 - 1.0
    """
    if not text or not text.strip():
        raise ValueError("Teks tidak boleh kosong.")

    # 1. Preprocessing — sama persis dengan saat training
    text_cleaned = clean_text(text)

    if not text_cleaned.strip():
        raise ValueError("Teks tidak mengandung kata yang dapat diproses.")

    # 2. Prediksi kategori
    pred_kategori       = _model_kategori.predict([text_cleaned])[0]
    proba_kategori      = _model_kategori.predict_proba([text_cleaned])[0]
    conf_kategori       = round(float(max(proba_kategori)), 4)

    # 3. Prediksi prioritas
    pred_prioritas      = _model_prioritas.predict([text_cleaned])[0]
    proba_prioritas     = _model_prioritas.predict_proba([text_cleaned])[0]
    conf_prioritas      = round(float(max(proba_prioritas)), 4)

    return {
        "text_original":          text,
        "text_cleaned":           text_cleaned,
        "kategori":               pred_kategori,
        "prioritas":              pred_prioritas,
        "confidence_kategori":    conf_kategori,
        "confidence_prioritas":   conf_prioritas,
    }


def get_model_classes() -> dict:
    """
    Mengembalikan daftar kelas yang dikenali model.
    Berguna untuk dokumentasi API dan debugging.
    """
    return {
        "kategori":  list(_model_kategori.classes_),
        "prioritas": list(_model_prioritas.classes_),
    }