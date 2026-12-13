import re
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

# ── Inisialisasi Sastrawi (dilakukan sekali saat modul di-import) ─────────────
# Ini penting agar tidak membuat ulang objek stemmer di setiap request API
_stemmer_factory    = StemmerFactory()
_stemmer            = _stemmer_factory.create_stemmer()

_stopword_factory   = StopWordRemoverFactory()
_stopword_remover   = _stopword_factory.create_stop_word_remover()

# Kata-kata penting domain tugas akademik yang TIDAK boleh dihapus stopword
# karena bermakna untuk klasifikasi (waktu, urgensi, kategori)
_KEEP_WORDS = {
    "besok", "malam", "pagi", "siang", "sore",
    "senin", "selasa", "rabu", "kamis", "jumat", "sabtu", "minggu",
    "depan", "ini", "lusa", "sekarang",
    "uts", "uas", "kuis", "ujian", "deadline",
    "tinggi", "sedang", "rendah", "mendesak", "segera",
}


def clean_text(text: str) -> str:
    """
    Pipeline preprocessing teks bahasa Indonesia untuk klasifikasi NLP.

    Tahapan:
    1. Case Folding   — ubah semua huruf jadi huruf kecil
    2. Cleaning       — hapus karakter spesial dan simbol
    3. Stopword       — hapus kata umum tidak bermakna (dengan pengecualian)
    4. Stemming       — normalisasi kata berimbuhan ke kata dasar (Sastrawi)
    5. Tokenization   — hapus spasi berlebih, normalkan spasi

    Args:
        text: Teks input bahasa Indonesia

    Returns:
        Teks yang sudah bersih dan siap diproses model NLP
    """
    if not isinstance(text, str) or not text.strip():
        return ""

    # 1. Case Folding: ubah semua huruf jadi huruf kecil
    text = text.lower()

    # 2. Cleaning: hapus karakter spesial, simbol, dan angka berlebih
    # Pertahankan huruf dan spasi, kemudian hapus tanda baca serta angka
    text = re.sub(r'[^\w\s]', ' ', text)   # hapus tanda baca
    text = re.sub(r'\d+', ' ', text)        # hapus angka (jam, tanggal)

    # 3. Stopword Removal dengan pengecualian kata domain penting
    #    Pisah kata, filter stopword tapi pertahankan _KEEP_WORDS
    tokens       = text.split()
    filtered     = []
    temp_text    = _stopword_remover.remove(text)
    temp_tokens  = set(temp_text.split())

    for token in tokens:
        # Pertahankan jika: lolos stopword remover ATAU masuk daftar keep
        if token in temp_tokens or token in _KEEP_WORDS:
            filtered.append(token)

    text = " ".join(filtered)

    # 4. Stemming: normalisasi kata berimbuhan ke kata dasar
    #    Contoh: "mengumpulkan" → "kumpul", "praktikum" → "praktikum"
    text = _stemmer.stem(text)

    # 5. Tokenization & Space Removal: hapus spasi berlebih
    text = " ".join(text.split())

    return text