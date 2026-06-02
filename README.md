# Graceful Tree Vigenère Research Repository

Repositori ini berisi artefak final penelitian **"Penguatan Vigenère Cipher Menggunakan Graceful Tree Labeling"** (Implementasi Metode Original GT-Vigenère).

## Ringkasan Temuan Penelitian
Penelitian ini mengeksplorasi penggunaan struktur graf (*Graceful Tree*) sebagai *Pseudo-Random Number Generator* (PRNG) untuk membangkitkan urutan kunci (*key generation*) pada algoritma Vigenère Cipher.
Eksperimen membuktikan bahwa penggunaan konfigurasi pohon yang lebih besar (seperti $B_{15}$) mampu menurunkan *Index of Coincidence* (IC) dan meningkatkan entropi *ciphertext*. Namun, evaluasi kriptanalisis yang ketat menunjukkan bahwa metode ini tetap mewarisi kerentanan fundamental Vigenère klasik, di mana *key period leakage* mencapai 100% dan kunci efektif dapat dibongkar secara penuh melalui *chosen-plaintext attack*.

## Struktur Folder

```text
.
├── README.md
├── gtv_end_to_end_experiment.py
├── laporan-akhir-mpp2.md
├── main.tex
├── dataset/
│   ├── manifest.sha256
│   ├── raw/
│   │   ├── moby_dick.txt
│   │   ├── pride_and_prejudice.txt
│   │   └── sherlock_holmes.txt
│   └── processed/
│       ├── D1_1KB.txt
│       ├── D2_10KB.txt
│       ├── D3_50KB.txt
│       └── D4_100KB.txt
├── results/
│   ├── chosen_plaintext_leakage.csv
│   ├── dataset_manifest.csv
│   ├── evaluation_results.csv
│   ├── summary_d4_100kb.csv
│   └── tree_configurations.csv
└── figures/
    ├── cryptanalysis_indicators_d4.png
    ├── entropy_ic_d4.png
    ├── metric_heatmaps.png
    ├── period_leakage_d4.png
    ├── resource_usage_d4.png
    ├── runtime_scaling.png
    └── tree_configurations.png
```

## Cara Menjalankan Ulang Eksperimen

Pastikan Anda memiliki Python 3.x terinstal beserta pustaka pendukung (`networkx`, `numpy`, `matplotlib`).

Jalankan skrip utama dari *root* direktori repositori ini:

```powershell
python gtv_end_to_end_experiment.py
```

Skrip ini akan secara otomatis menjalankan seluruh alur kerja (mengunduh dataset, memproses teks, membangun pohon graf, melakukan enkripsi/dekripsi, menghitung metrik, serta meng-generate grafik). Proses ini akan memperbarui atau membuat file-file berikut:
- Direktori dataset: `dataset/raw/`, `dataset/processed/`, `dataset/manifest.sha256`
- Data evaluasi: `results/*.csv`
- Grafik perbandingan: `figures/*.png`

## File Utama

- `gtv_end_to_end_experiment.py`: *Pipeline end-to-end* yang mengeksekusi seluruh pengujian komputasional, mulai dari persiapan dataset hingga evaluasi statistik dan pembuatan grafik.
- `laporan-akhir-mpp2.md`: Dokumen laporan akhir penelitian yang telah direvisi secara kritis, mengintegrasikan hasil empiris beserta gambar visualisasinya secara langsung.
- `main.tex`: Versi kode sumber LaTeX dari laporan akhir penelitian, siap untuk di-*compile* pada LaTeX editor (Overleaf, TeXstudio, dsb).
- `results/evaluation_results.csv`: Rekapitulasi hasil perhitungan metrik evaluasi pada seluruh kombinasi dataset dan metode.
- `results/chosen_plaintext_leakage.csv`: Data uji keamanan yang mendemonstrasikan kebocoran periodik kunci (melalui input teks seperti `AAAA...`, `BBBB...`).
- `figures/`: Kumpulan gambar histogram, *scatter plot*, dan visualisasi struktur pohon yang secara otomatis dihasilkan oleh eksperimen.

## Metrik Evaluasi Kriptografis

*Pipeline* pada repositori ini melakukan evaluasi ketat mencakup parameter berikut:
- *Decryption Validation* (Validasi keutuhan pesan 100%)
- Distribusi Frekuensi: *Shannon Entropy*, *Index of Coincidence (IC)*, *Chi-square Uniformity*, *Chi-square English*
- Deteksi Pola: *Serial correlation*, *Autocorrelation peak*, *Kasiski repetition*, *Bit-balance deviation*
- Kelemahan Kunci: *Key-period leakage*, *Avalanche propagation span*
- Uji Serangan: *Chosen-plaintext leakage* / *Known-plaintext attack*
- Efisiensi Sistem: Waktu eksekusi komputasi (*runtime*) dan *Peak memory* (*tracemalloc*)
