# Smart Task Manager — Klasifikasi Tugas Mahasiswa Berbasis NLP

Smart Task Manager adalah aplikasi web manajemen tugas mahasiswa yang mengotomatiskan pengelompokan kategori dan penentuan prioritas tugas menggunakan Natural Language Processing (NLP). Pengguna cukup menulis deskripsi tugas dalam bahasa Indonesia, dan sistem akan memprediksi kategori serta tingkat prioritasnya secara otomatis lewat model TF-IDF + Support Vector Machine (SVM).

Proyek ini dikembangkan sebagai bagian dari proyek skripsi tentang klasifikasi tugas akademik menggunakan TF-IDF dan Support Vector Machine (SVM) melalui REST API.

> **Catatan portofolio dan privasi:** repositori publik ini ditujukan untuk demonstrasi dengan data sintetis. Data survei responden, dataset hasil olahan, database lokal, model hasil pelatihan, dan file konfigurasi lokal tidak disertakan. Akurasi dari model demo sintetis bukan hasil penelitian skripsi dan tidak boleh digunakan untuk mengklaim performa pada data responden.

## Tujuan Sistem

Mengklasifikasikan deskripsi tugas mahasiswa ke dalam:
- **Kategori**: Tugas Kuliah, Praktikum, Ujian, Organisasi
- **Prioritas**: Tinggi, Sedang, Rendah

sehingga mahasiswa tidak perlu menentukan kategori dan prioritas secara manual setiap kali menambahkan tugas baru.

## Fitur Utama

- Registrasi dan login untuk demonstrasi alur aplikasi
- Sesi login berbasis token sementara (in-memory), dikirim lewat header `token`
- Penambahan tugas baru dengan prediksi kategori, prioritas, dan skor keyakinan (confidence) secara otomatis
- Daftar tugas dengan filter berdasarkan kategori, prioritas, dan status selesai, terurut berdasarkan prioritas
- Edit status (selesai/belum) dan hapus tugas
- Endpoint terpisah untuk uji coba prediksi teks tanpa harus login (`/api/v1/predict`)
- Dashboard responsif untuk desktop dan mobile

> **Batasan demo:** autentikasi dan penyimpanan sesi saat ini dibuat untuk demonstrasi lokal, bukan penggunaan production atau pengelolaan data sensitif. Password masih di-hash dengan SHA-256 tanpa salt, dan sesi akan hilang saat server dimulai ulang.

## Teknologi yang Digunakan

| Layer | Teknologi |
|---|---|
| Frontend | HTML, CSS, JavaScript (vanilla, tanpa framework) |
| Backend | FastAPI 0.136.1, Pydantic |
| Database | SQLite, diakses lewat SQLAlchemy ORM |
| NLP | Scikit-learn (TF-IDF + SVM), Sastrawi (stemming & stopword bahasa Indonesia) |
| Pendukung | pandas, numpy, joblib, matplotlib (visualisasi evaluasi) |
| Server | Uvicorn |

## Struktur Proyek Ringkas

```text
smart-task-manager-nlp-portfolio/
├── README.md
├── ARCHITECTURE.md
├── PROJECT_STRUCTURE.md
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/v1/auth.py
│   │   ├── api/v1/tasks.py
│   │   ├── api/v1/endpoints.py
│   │   ├── core/preprocessing.py
│   │   ├── core/nlp_inference.py
│   │   └── db/{models.py, session.py}
│   ├── data/                 # dibuat lokal untuk demo; tidak dilacak Git
│   ├── models/               # model demo lokal; tidak dilacak Git
│   ├── scripts/              # generator sintetis dan pelatihan demo
│   └── requirements.txt
└── frontend/
    ├── index.html
    ├── login.html
    └── assets/{css/style.css, js/app.js}
```

Penjelasan lengkap ada di [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md).

## Data dan Privasi

- Dataset survei mentah maupun hasil olahannya tetap berada di penyimpanan lokal yang aksesnya dibatasi. Jangan memasukkannya ke commit, issue, release, tangkapan layar, atau artefak CI.
- File model (`.pkl`) juga tidak dilacak. Model bisa menyimpan pola atau contoh dari data latih, sehingga jangan menganggap model terlatih dari survei aman untuk dibagikan.
- Data demo dibuat dari template sintetis melalui skrip di `backend/scripts/`. Data sintetis berguna untuk demonstrasi alur, bukan pengganti data penelitian atau bukti performa pada responden.
- Untuk memublikasikan hasil penelitian, pastikan dulu izin pembimbing/kampus dan persetujuan terkait. Jika diizinkan, bagikan hanya statistik agregat yang sudah ditinjau dan tidak mengungkap responden.
- `.gitignore` mencegah file lokal baru ikut dilacak, tetapi tidak menghapus file yang sudah pernah masuk riwayat Git. Periksa file sebelum commit dan jangan mengunggah data sensitif ke repo privat sebagai pengganti penyimpanan aman.

## Quick Start

### 1. Siapkan environment Python

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Buat model demo dari data sintetis

Jalankan dari folder `backend`. Langkah ini hanya menggunakan dataset sintetis yang dibuat oleh generator. `train_model.py` memeriksa penanda sumber dan menolak data yang bukan sintetis.

```bash
python scripts/generate_dataset.py
python scripts/convert_to_csv.py
python scripts/train_model.py
```

Angka akurasi yang ditampilkan adalah evaluasi holdout pada data sintetis yang dibuat dari template. Angka tersebut hanya ilustrasi teknis, bukan hasil evaluasi skripsi pada survei.

### 3. Jalankan backend

Masih dari folder `backend`:

```bash
uvicorn app.main:app --reload
```

Model demo harus dibuat terlebih dahulu. Tabel database lokal (`smart_task.db`) dibuat otomatis saat server pertama kali dijalankan dan tidak dilacak Git.

### 4. Jalankan frontend

Di terminal baru dari folder root proyek, frontend berupa HTML/CSS/JS statis dapat dibuka langsung atau dilayani lewat server statis sederhana:

```bash
cd frontend
python -m http.server 8080
```

### 5. Akses aplikasi

- Frontend: http://localhost:8080 (atau buka `login.html` langsung via `file:///`)
- Dokumentasi API interaktif (Swagger): http://127.0.0.1:8000/docs
- Root API: http://127.0.0.1:8000/

Swagger UI memakai aset CDN bawaan FastAPI, sehingga browser perlu koneksi internet untuk menampilkan antarmukanya.

## Endpoint Utama

### Autentikasi (`/api/v1/auth`)
| Method | Endpoint | Keterangan |
|---|---|---|
| POST | `/register` | Daftar akun baru |
| POST | `/login` | Login, mengembalikan token sesi |
| POST | `/logout` | Menghapus token sesi aktif |

### Manajemen Tugas (`/api/v1/tasks`) — butuh header `token`
| Method | Endpoint | Keterangan |
|---|---|---|
| POST | `/` | Tambah tugas baru + prediksi NLP otomatis |
| GET | `/` | Ambil semua tugas milik user (bisa difilter `kategori`, `prioritas`, `is_done`) |
| GET | `/{id}` | Detail satu tugas |
| PATCH | `/{id}` | Ubah status selesai/belum |
| DELETE | `/{id}` | Hapus tugas |

### NLP Prediksi (`/api/v1`)
| Method | Endpoint | Keterangan |
|---|---|---|
| POST | `/predict` | Klasifikasi teks tugas tanpa login (uji coba model) |
| GET | `/health` | Cek status API dan model NLP |
| GET | `/model-info` | Daftar label kategori dan prioritas yang dikenali model |

## Alur Kerja Sistem

1. Pengguna login dan menulis deskripsi tugas di frontend.
2. Frontend mengirim request ke `POST /api/v1/tasks` dengan header `token`.
3. Backend memvalidasi token, lalu memanggil `app.core.preprocessing.clean_text()` untuk membersihkan teks (case folding, cleaning, stopword removal dengan pengecualian domain, stemming Sastrawi).
4. Teks bersih diubah menjadi vektor TF-IDF, lalu diprediksi oleh dua model SVM (`model_kategori.pkl` dan `model_prioritas.pkl`) melalui `app.core.nlp_inference.predict()`.
5. Hasil kategori, prioritas, dan confidence disimpan ke tabel `tasks`.
6. Dashboard menampilkan daftar tugas beserta hasil klasifikasinya, terurut berdasarkan prioritas.

## Dokumentasi Lain

- [ARCHITECTURE.md](ARCHITECTURE.md) — penjelasan arsitektur sistem, alur autentikasi, dan pipeline model NLP.
- [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) — penjelasan detail setiap folder dan modul.

## Catatan Penelitian

README ini menjelaskan implementasi perangkat lunak, bukan menggantikan laporan atau hasil penelitian. Untuk metodologi, dataset, dan hasil evaluasi skripsi, gunakan dokumen akademik yang telah disetujui pembimbing. Jangan menyajikan metrik model demo sintetis sebagai hasil eksperimen pada survei.
