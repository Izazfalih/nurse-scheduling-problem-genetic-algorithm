# Penjadwalan Shift Perawat dengan Algoritma Genetika

Implementasi **Nurse Scheduling Problem (NSP)** menggunakan **Algoritma Genetika (Genetic Algorithm)** untuk mengoptimalkan jadwal shift kerja perawat di rumah sakit. Studi kasus: **10 perawat** yang dijadwalkan selama **30 hari** ke dalam 3 sif kerja (Pagi, Siang, Malam).

Parameter algoritma mengacu pada penelitian Andriansyah (2019).

## Deskripsi Singkat

Program mencari kombinasi jadwal shift terbaik yang memenuhi kebutuhan minimal perawat per sif sambil meminimalkan pelanggaran terhadap 10 aturan penjadwalan (constraint). Setiap solusi dievaluasi menggunakan sistem penalti — semakin kecil penalti, semakin baik jadwalnya. Tujuan akhirnya adalah mencapai **penalti = 0** (jadwal sempurna).

## Konfigurasi Studi Kasus

| Parameter | Nilai |
|-----------|-------|
| Jumlah Perawat | 10 (P1–P10) |
| Jumlah Hari | 30 |
| Sif Kerja | Pagi, Siang, Malam |
| Kebutuhan Minimal Pagi | 2 perawat |
| Kebutuhan Minimal Siang | 2 perawat |
| Kebutuhan Minimal Malam | 1 perawat |

## Parameter Algoritma Genetika

| Parameter | Nilai |
|-----------|-------|
| Ukuran Populasi (`POP_SIZE`) | 80 |
| Maksimal Generasi (`MAX_GENERATION`) | 1000 |
| Laju Mutasi (`MUTATION_RATE`) | 0.05 |
| Ukuran Elite (`ELITE_SIZE`) | 10 |

## Aturan Penjadwalan (Constraint) & Bobot Penalti

| Kode | Aturan | Bobot |
|------|--------|-------|
| P1  | Satu perawat hanya boleh masuk 1 sif per hari (*hard constraint*) | 100 |
| P2  | Tidak boleh lebih dari 2 shift pagi berturut-turut | 20 |
| P3  | Tidak boleh lebih dari 2 shift siang berturut-turut | 20 |
| P4  | Tidak boleh lebih dari 2 shift malam berturut-turut | 30 |
| P5  | Tidak boleh libur lebih dari 2 hari berturut-turut | 20 |
| P6  | Distribusi total shift malam harus merata | 20 |
| P7  | Setelah 2 shift malam berturut-turut wajib libur | 30 |
| P8  | Setelah shift malam, besoknya dilarang masuk pagi/siang | 30 |
| P9  | Total beban kerja semua sif sebulan harus adil | 20 |
| P10 | Minimal mendapat 1 kali libur di akhir pekan per bulan | 20 |

## Alur Kerja Algoritma

1. **Inisialisasi Populasi** — membuat jadwal acak yang sudah mengunci aturan P1 (satu perawat tidak diambil dua kali di hari yang sama).
2. **Perhitungan Penalti** — mengevaluasi setiap jadwal terhadap 10 constraint.
3. **Fungsi Fitness** — `1 / (1 + penalti) × 10000` (invers scaling).
4. **Seleksi Elitisme** — mempertahankan individu terbaik ke generasi berikutnya.
5. **One-Point Crossover** — perkawinan silang dua induk pada satu titik potong.
6. **Reciprocal Exchange Mutation** — menukar perawat antar sif pada hari yang sama.
7. **Terminasi** — berhenti jika penalti mencapai 0 atau mencapai 1000 generasi.

## Cara Menjalankan

Tidak memerlukan dependensi eksternal — cukup Python standar (modul `random` dan `copy`).

```bash
python main.py
```

> Catatan: `random.seed(42)` dikunci di dalam kode agar hasil eksperimen konsisten dan dapat direplikasi ulang.

## Contoh Output

Program menampilkan progres optimasi tiap 100 generasi, lalu mencetak jadwal final dan rangkuman metrik:

```
Mulai Proses Optimasi Jadwal...

Generasi    0 | Penalty Terbaik: ...
Generasi  100 | Penalty Terbaik: ...
...

============================================================
HASIL ALOKASI JADWAL SHIFT FINAL
============================================================
Hari  1 (Senin  ) -> Pagi: P3, P7 | Siang: P1, P9 | Malam: P5
...

============================================================
RANGKUMAN METRIK EVALUASI
============================================================
Total Penalti Akhir : ...
Nilai Fitness Final : ...
============================================================
```

## Struktur Kode

| Fungsi | Keterangan |
|--------|------------|
| `random_chromosome()` / `initialize_population()` | Membangkitkan populasi awal |
| `calculate_penalty()` | Menghitung pelanggaran 10 constraint |
| `fitness()` | Mengonversi penalti menjadi nilai fitness |
| `elitist_selection()` | Seleksi individu terbaik |
| `crossover()` | One-point crossover |
| `mutation()` | Reciprocal exchange mutation |
| `genetic_algorithm()` | Engine utama loop generasi |
| `print_schedule()` / `print_summary()` | Visualisasi jadwal dan metrik |
