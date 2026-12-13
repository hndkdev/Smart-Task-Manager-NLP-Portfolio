import random
import json
import os

# ============================================================
# generate_dataset.py
# Output: data/raw/synthetic_labeled.json
# ============================================================

kata_kerja_tugas = ["Kumpul", "Deadline", "Kerjakan", "Kirim", "Submit", "Cek", "Tugas", "Ada kuis"]
kata_kerja_pengingat = ["Jangan lupa", "Ingat", "Tolong ingatkan", "Pastikan", "Wajib hadir", "Harap datang"]
kata_kerja_info = ["Jadwal", "Pengumuman", "Info", "Pemberitahuan", "Kabar", "Update"]

matkul = ["Jaringan Komputer", "Kalkulus", "Pemrograman Web", "Sistem Operasi",
          "Matematika Diskrit", "Basis Data", "Kecerdasan Buatan", "Struktur Data",
          "Algoritma", "Rekayasa Perangkat Lunak"]
waktu_dekat  = ["hari ini", "besok pagi", "jam 10 pagi ini", "2 jam lagi", "sore ini", "malam ini"]
waktu_sedang = ["hari senin", "hari rabu", "hari jumat", "3 hari lagi", "minggu ini", "lusa"]
waktu_jauh   = ["minggu depan", "2 minggu lagi", "bulan depan", "tanggal 20", "akhir bulan"]
tempat_praktikum   = ["Lab Jaringan", "Lab Komputer", "Lab Fisika", "Lab RPL", "Lab Multimedia"]
kegiatan_organisasi = ["BEM", "Himpunan Mahasiswa", "UKM Robotik", "panitia seminar",
                       "divisi media sosial", "kepanitiaan wisuda"]

def get_prioritas(waktu):
    if waktu in waktu_dekat:  return "Tinggi"
    if waktu in waktu_sedang: return "Sedang"
    return "Rendah"

def generate_tugas_kuliah(n):
    templates = [
        "Kerjakan tugas {m} dan kumpulkan {w}",
        "Tugas {m} harus dikumpulkan {w}, jangan sampai terlambat",
        "Deadline tugas besar {m} adalah {w}",
        "Submit laporan tugas {m} {w} sebelum tengah malam",
        "Saya punya tugas {m} yang harus dikumpulkan {w}",
        "Ada tugas individu {m} dengan deadline {w}",
        "Tolong ingatkan, tugas {m} dikumpulkan {w}",
        "Laporan akhir {m} harus selesai dan dikirim {w}",
        "Kumpul tugas kelompok {m} {w} via email dosen",
        "Buat rangkuman materi {m} dan submit {w}",
    ]
    results = []
    for _ in range(n):
        m = random.choice(matkul)
        w = random.choice(waktu_dekat + waktu_sedang + waktu_jauh)
        text = random.choice(templates).format(m=m, w=w)
        sm = text.find(m); em = sm + len(m)
        sw = text.find(w); ew = sw + len(w)
        results.append({"text": text, "kategori": "Tugas Kuliah",
                        "prioritas": get_prioritas(w),
                        "entities": [(sm, em, "MATKUL"), (sw, ew, "WAKTU")]})
    return results

def generate_praktikum(n):
    templates = [
        "Laporan praktikum {m} di {lab} harus dikumpulkan {w}",
        "Praktikum {m} akan diadakan {w} di {lab}",
        "Kumpulkan laporan sementara praktikum {m} {w}",
        "Jangan lupa revisi laporan praktikum {m} sebelum {w}",
        "Pre-test praktikum {m} dilaksanakan {w} di {lab}",
        "Asisten {lab} meminta laporan praktikum {m} dikumpulkan {w}",
        "Responsi praktikum {m} jadwalnya {w}",
        "Asistensi laporan akhir praktikum {m} {w} di {lab}",
        "Praktikum {m} sesi {w} wajib bawa modul",
        "Laporan akhir praktikum {m} deadline {w}",
    ]
    results = []
    for _ in range(n):
        m   = random.choice(matkul)
        w   = random.choice(waktu_dekat + waktu_sedang + waktu_jauh)
        lab = random.choice(tempat_praktikum)
        text = random.choice(templates).format(m=m, w=w, lab=lab)
        sm = text.find(m); em = sm + len(m)
        sw = text.find(w); ew = sw + len(w)
        results.append({"text": text, "kategori": "Praktikum",
                        "prioritas": get_prioritas(w),
                        "entities": [(sm, em, "MATKUL"), (sw, ew, "WAKTU")]})
    return results

def generate_ujian(n):
    jenis_ujian = ["UTS", "UAS", "kuis", "ujian tengah semester",
                   "ujian akhir semester", "ujian susulan", "remedial"]
    templates = [
        "{u} {m} dilaksanakan {w}, persiapkan diri dari sekarang",
        "Belajar untuk {u} {m} yang akan diadakan {w}",
        "Ada {u} {m} {w}, jangan sampai lupa bawa kartu ujian",
        "{u} {m} {w} mencakup materi bab 1 sampai 5",
        "Persiapkan materi untuk {u} {m} yang diadakan {w}",
        "Jadwal {u} {m} sudah keluar, waktunya {w}",
        "{u} {m} berlangsung {w} di ruang ujian utama",
        "Reminder: {u} {m} tinggal {w} lagi",
        "Daftar hadir {u} {m} dibuka {w}",
        "Materi {u} {m} harus dikuasai sebelum {w}",
    ]
    results = []
    for _ in range(n):
        m = random.choice(matkul)
        w = random.choice(waktu_dekat + waktu_sedang + waktu_jauh)
        u = random.choice(jenis_ujian)
        text = random.choice(templates).format(m=m, w=w, u=u)
        sm = text.find(m); em = sm + len(m)
        sw = text.find(w); ew = sw + len(w)
        results.append({"text": text, "kategori": "Ujian",
                        "prioritas": get_prioritas(w),
                        "entities": [(sm, em, "MATKUL"), (sw, ew, "WAKTU")]})
    return results

def generate_organisasi(n):
    jenis_kegiatan = ["rapat", "rapat koordinasi", "pertemuan rutin", "agenda",
                      "sidang", "musyawarah", "diskusi", "briefing", "evaluasi"]
    templates = [
        "{kg} {org} diadakan {w}, harap hadir tepat waktu",
        "Ada {kg} {org} {w} yang wajib dihadiri",
        "Jangan lupa {kg} {org} {w}, konfirmasi kehadiran ke ketua",
        "Kumpulkan laporan kegiatan {org} sebelum {kg} {w}",
        "{kg} {org} {w} membahas program kerja semester ini",
        "Anggota {org} wajib hadir di {kg} yang berlangsung {w}",
        "Notulen {kg} {org} harus dikirim ke grup {w}",
        "Persiapkan proposal kegiatan {org} untuk {kg} {w}",
        "{org} mengadakan {kg} {w}, semua pengurus wajib hadir",
        "Deadline laporan pertanggungjawaban {org} untuk {kg} {w}",
    ]
    results = []
    for _ in range(n):
        w   = random.choice(waktu_dekat + waktu_sedang + waktu_jauh)
        org = random.choice(kegiatan_organisasi)
        kg  = random.choice(jenis_kegiatan)
        text = random.choice(templates).format(w=w, org=org, kg=kg)
        sw = text.find(w); ew = sw + len(w)
        results.append({"text": text, "kategori": "Organisasi",
                        "prioritas": get_prioritas(w),
                        "entities": [(sw, ew, "WAKTU")]})
    return results

def generate_all(n_per_class=150):
    data = (generate_tugas_kuliah(n_per_class) + generate_praktikum(n_per_class) +
            generate_ujian(n_per_class) + generate_organisasi(n_per_class))
    random.shuffle(data)
    return data

if __name__ == "__main__":
    from collections import Counter

    random.seed(42)
    N_PER_CLASS = 150
    data = generate_all(N_PER_CLASS)

    output_path = os.path.join("data", "raw", "synthetic_labeled.json")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    print(f"Generated {len(data)} synthetic examples: {output_path}")
    print(f"Categories: {dict(Counter(d['kategori'] for d in data))}")
    print(f"Priorities: {dict(Counter(d['prioritas'] for d in data))}")
    print(f"Example:\n{json.dumps(data[0], indent=2, ensure_ascii=False)}")