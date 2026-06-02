# LAPORAN AKHIR
**Metodologi Penelitian dan Proposal 2 Kelas D 2526-2**

---

**Judul Penelitian:**
Penguatan Vigenère Cipher Menggunakan Graceful Tree Labeling

**Nama Mahasiswa:** Adrian Fathan Imama
**NIM:** 232410103047  
**Dosen Pembimbing:** Prof. Drs. Antonius Cahya Prihandoko, M.App.Sc., Ph.D

Program Studi Informatika
Fakultas Ilmu Komputer
Universitas Jember
2026

---

## 1. Pendahuluan Singkat

### 1.1 Latar Belakang Masalah
Perkembangan teknologi informasi yang pesat telah meningkatkan kebutuhan akan sistem keamanan data digital yang tangguh dan efisien. Vigenère Cipher merupakan salah satu algoritma kriptografi klasik yang masih banyak digunakan dalam studi dasar karena efisiensi dan kemudahan implementasinya. Namun, Vigenère Cipher memiliki kelemahan fundamental terhadap *frequency analysis*, *Kasiski examination*, dan *brute force attack* khususnya apabila panjang kuncinya pendek dan berpola.

Salah satu pendekatan potensial untuk memperkuat mekanisme kunci klasik ini berasal dari bidang teori graf, khususnya konsep *graph labeling*. *Graceful labeling* adalah proses pelabelan pada simpul (vertex) suatu graf dengan himpunan bilangan bulat sedemikian rupa sehingga selisih mutlak label antar simpul yang bertetangga menghasilkan label sisi (edge) yang unik dan berurutan secara bijektif. Distribusi label yang dihasilkan bersifat kompleks dan deterministik.

Penelitian terdahulu (Prihandoko dkk., 2022; Pasaribu dkk., 2021) telah menunjukkan bahwa teori graf dapat digunakan untuk membangkitkan kunci (*key generation*) atau tabel substitusi statis. Penelitian ini bertujuan untuk mengevaluasi penerapan struktur pohon berlabel graceful (*Graceful Tree*) sebagai *Pseudo-Random Number Generator* (PRNG) untuk membangkitkan urutan kunci secara dinamis melalui penelusuran (*traversal*) pohon. Penelusuran ini akan menghasilkan kunci periodik yang diterapkan pada Vigenère Cipher, guna menguji apakah kompleksitas topologi graf mampu meningkatkan distribusi frekuensi ciphertext dan menutupi periodisitas kunci dibandingkan Vigenère standar.

### 1.2 Rumusan Masalah
1. Bagaimana merancang dan mengimplementasikan algoritma pembangkitan kunci Vigenère Cipher berbasis *graceful labeling Tree Graf* melalui *preorder traversal*?
2. Bagaimana pengaruh panjang periode kunci yang dihasilkan oleh *Graceful Tree Graf* terhadap tingkat keacakan *ciphertext*, diukur melalui entropi Shannon dan *index of coincidence* (IC)?
3. Bagaimana ketahanan metode *Graceful Tree Vigenère* terhadap analisis kriptografi (seperti pengujian periode kunci dan *chosen-plaintext attack*) dibandingkan dengan Vigenère Cipher standar?

### 1.3 Metodologi Penelitian
Penelitian ini menggunakan metode eksperimental komputasional yang mencakup tahapan: (1) Pengumpulan dan prapemrosesan dataset teks berbahasa Inggris dari Project Gutenberg; (2) Pembuatan struktur pohon (seperti *star*, *path*, *caterpillar*, dan *balanced binary tree*) beserta *graceful labeling*-nya; (3) Implementasi algoritma enkripsi Vigenère standar dan *Graceful Tree Vigenère* menggunakan Python; (4) Pengujian kualitas *ciphertext* (Entropi, IC, uji Chi-square); dan (5) Analisis kerentanan kriptografi (*Kasiski test*, deteksi periode kunci, uji *avalanche*, dan *chosen-plaintext attack*) serta pengukuran kinerja komputasi (*runtime* dan *memory*).

---

## 2. Implementasi Rencana & Progress Penelitian

### 2.1 Rencana Operasional Penelitian
Penelitian dilaksanakan mulai Oktober hingga Desember 2025 dengan rencana sebagai berikut:
- **Minggu 1–2 (Okt):** Studi literatur dan persiapan lingkungan kerja Python (`networkx`, `numpy`, `matplotlib`).
- **Minggu 3–4 (Okt–Nov):** Perancangan pembentukan *tree* dan algoritma *backtracking* untuk *graceful labeling*.
- **Minggu 5–6 (Nov):** Pengumpulan dataset dari Project Gutenberg dan prapemrosesan data (A-Z).
- **Minggu 7–8 (Nov):** Implementasi Vigenère standar dan GT-Vigenère serta pengujian metrik statistik (Entropi, IC).
- **Minggu 9–10 (Des):** Simulasi eksploitasi kriptanalisis (*period leakage*, *chosen-plaintext*).
- **Minggu 11–12 (Des):** Evaluasi hasil, visualisasi grafik, dan penyusunan laporan.

**Kebutuhan Instrumen:**
- Perangkat Keras: Laptop berprosesor Intel Core i5 Gen 11, RAM 16 GB.
- Perangkat Lunak: Python 3.11 dengan pustaka *Data Science* pendukung.

### 2.2 Penyesuaian Terhadap Kendala Teknis
Dalam implementasinya, ditemukan kendala pada skalabilitas algoritma *graceful labeling*. Algoritma *backtracking* dasar memiliki kompleksitas eksponensial yang menyebabkan *timeout* pada pohon berorde lebih dari 12 simpul. 
**Adaptasi yang dilakukan:** Penggunaan pohon dibatasi pada konfigurasi ukuran 5 hingga 15 simpul ($S_5, P_6, C_{10}, B_{15}$). Optimasi heuristik dengan mengurutkan derajat simpul secara *descending* (*fail-first principle*) diterapkan untuk mempercepat *pruning* pada proses pelabelan graf.

### 2.3 Dokumentasi Progres Pelaksanaan
Keseluruhan implementasi telah diselesaikan. Program *end-to-end* yang mengeksekusi pengumpulan data, enkripsi, dan visualisasi hasil terpusat pada *script* `gtv_end_to_end_experiment.py`. Output hasil riset direkam dalam bentuk CSV di folder `results/` dan grafik perbandingan metrik di folder `figures/`.

---

## 3. Dataset Penelitian: Pengumpulan & Validasi

### 3.1 Teknik Pengumpulan Data Primer
Dataset dikumpulkan secara otomatis melalui metode *scraping* dari domain publik Project Gutenberg. Teks bahasa Inggris dipilih karena distribusi frekuensi hurufnya yang baku (standar IC bahasa Inggris ≈ 0.0665) yang ideal untuk dievaluasi perubahannya setelah enkripsi. Teks bersumber dari karya sastra: *Pride and Prejudice* (Jane Austen), *Moby Dick* (Herman Melville), dan *The Adventures of Sherlock Holmes* (Arthur Conan Doyle).

### 3.2 Proses Pengolahan Data Awal
Teks yang diunduh (data mentah) melalui tahapan *preprocessing* menggunakan modul `re` dan `unicodedata` pada Python. Proses meliputi normalisasi karakter *unicode* ke ASCII, penghapusan tanda baca, angka, dan spasi, serta konversi seluruh huruf menjadi huruf kapital (A-Z).

### 3.3 Validasi Kualitas Data
Validasi data meliputi tiga tahapan:
1. **Pembersihan Data (Cleaning):** Seluruh file diverifikasi secara ketat hanya berisi karakter A-Z tanpa terkecuali.
2. **Konsistensi Distribusi:** Dilakukan *Chi-square test* terhadap frekuensi standar bahasa Inggris. Seluruh dataset menunjukkan nilai *Index of Coincidence* dasar antara 0.0629 hingga 0.0664, memastikan kualitas teks linguistik yang representatif.
3. **Reliabilitas Dataset:** Dataset dipotong menjadi varian ukuran presisi 1 KB, 10 KB, 50 KB, dan 100 KB. Hasil final direkam integritasnya menggunakan *hash* SHA-256 yang didokumentasikan di `manifest.sha256`.

### 3.4 Dokumentasi Dataset
Dataset final diorganisasikan pada direktori repositori proyek:
- Mentah: `dataset/raw/*.txt`
- Final: `dataset/processed/D1_1KB.txt`, `D2_10KB.txt`, `D3_50KB.txt`, `D4_100KB.txt`
- Rekam Jejak Integritas: `results/dataset_manifest.csv`

---

## 4. Eksperimen & Implementasi Metode

### 4.1 Eksplorasi Data dan Analisis Deskriptif
Analisis pendahuluan menunjukkan bahwa dataset *plaintext* D4 (100 KB, *Sherlock Holmes*) memiliki Entropi sebesar 4.179 bits/char dan IC 0.0649. Karakteristik ini mencerminkan tingginya redundansi bahasa alami, yang menjadikannya sasaran empuk bagi *frequency analysis*.

### 4.2 Implementasi Metode/Algoritma Penelitian
Algoritma *Graceful Tree Vigenère* (GT-Vigenère) diimplementasikan berdasarkan integrasi struktur graf dan substitusi modular Vigenère:
1. **Pembentukan Pohon & Pelabelan:** Pohon dibangun berdasarkan parameter struktur ($S_5, P_6, C_{10}, B_{15}$). Fungsi `graceful_labeling` memberikan label $f(v)$ dengan rentang $\{0, ..., |E|\}$ ke simpul pohon $v$.
2. **Pembangkitan Kunci (Key Generation):** Dilakukan penelusuran *preorder traversal* pada pohon. Nilai kunci dasar (*key_base*) dibentuk dengan mengambil fungsi modulo 26 dari setiap label simpul yang dikunjungi berurutan: `key_base = [label[v] % 26 for v in traversal]`.
3. **Proses Enkripsi:** Enkripsi dilakukan murni secara Vigenère standar ($C_i = (P_i + K_i) \mod 26$), di mana kunci dasar (*key_base*) direplikasi secara siklik sepanjang teks *plaintext*.

Berikut adalah bentuk topologi dari masing-masing model graf beserta rute traversalnya:

**Gambar 4.1 Visualisasi Struktur Pohon Graceful dan Preorder Traversal**  
![Visualisasi Struktur Pohon](figures/tree_configurations.png)

Implementasi teknis fungsi enkripsi pada kelas `GracefulTreeVigenere`:
```python
def encrypt(self, plaintext: str) -> tuple[str, list[int]]:
    p = text_to_indices(plaintext)
    key = self.get_key(len(p)) # Mengulang urutan key_base sepanjang plaintext
    return indices_to_text([(a + b) % 26 for a, b in zip(p, key)]), key
```

### 4.3 Pengujian Awal dan Tuning Parameter
Pengujian awal diverifikasi pada dataset D1 (1 KB) dengan melakukan enkripsi dan dekripsi. Verifikasi pemulihan data *(decrypt_ok)* tercapai pada tingkat 100% untuk semua metode (Vigenère standar dan varian GT-Vigenère). Nilai *key_base* dipastikan selalu identik untuk setiap konfigurasi pohon yang sama (bersifat deterministik).

### 4.4 Evaluasi Performa Model
Evaluasi performa dieksekusi melalui `gtv_end_to_end_experiment.py` terhadap ukuran D4 (100 KB). Metode pembanding adalah Vigenère standar dengan kunci 4 karakter ("UNEJ") dan 11 karakter ("KRIPTOGRAFI").

**Tabel 4.1 Ringkasan Evaluasi Kinerja (Dataset D4 100KB)** *(Merujuk pada results/evaluation_results.csv)*

| Metode | Key Length | Entropi (bits) | IC | Autocorr Peak | Kasiski Hits | Avalanche Span | Waktu Enkripsi |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| Vigenere-4 | 4 | 4.5543 | 0.0453 | 0.0669 | 42794 | 1.0 | 36.79 ms |
| Vigenere-11 | 11 | 4.6716 | 0.0399 | 0.0668 | 44255 | 1.0 | 35.10 ms |
| GT-S5 | 5 | 4.6302 | 0.0419 | 0.0666 | 43944 | 1.0 | 31.29 ms |
| GT-P6 | 6 | 4.6483 | 0.0410 | 0.0677 | 44155 | 1.0 | 33.23 ms |
| GT-C10 | 10 | 4.6851 | 0.0392 | 0.0660 | 44669 | 1.0 | 34.01 ms |
| GT-B15 | 15 | **4.6953** | **0.0387** | 0.0660 | 43405 | 1.0 | 31.37 ms |

Pola metrik di atas jika direkapitulasi melalui instrumen uji panas (*heatmap*) untuk keempat ukuran dataset dapat dilihat pada gambar di bawah:

**Gambar 4.2 Heatmap Metrik Evaluasi End-to-End Seluruh Dataset**  
![Heatmap Metrik Evaluasi](figures/metric_heatmaps.png)

Selain evaluasi distribusi frekuensi, eksperimen menyertakan simulasi serangan kriptanalisis berdasarkan *known-plaintext* dan *chosen-plaintext* *(Merujuk pada results/chosen_plaintext_leakage.csv)*. Jika *ciphertext* dienkripsi dari teks homolog (contoh: "AAAAA..."), tingkat kebocoran kunci (`chosen_plaintext_leaks_key`) terukur secara absolut sebesar **1.000 (100%)** pada seluruh algoritma Vigenère standar maupun GT-Vigenère.

---

## 5. Analisis Hasil Eksperimen

### 5.1 Interpretasi Hasil Eksperimen Terhadap Tujuan Penelitian
Penelitian ini bertujuan untuk mengevaluasi efektivitas *Graceful Tree Graf* dalam meningkatkan keamanan Vigenère Cipher. Berdasarkan visualisasi pada Gambar 5.1 dan metrik pada Tabel 4.1, konfigurasi pohon terbesar yakni GT-$B_{15}$ berhasil menghasilkan Entropi tertinggi (4.6953 bits) dan IC terendah (0.0387, sangat mendekati IC acak murni 0.0384).

**Gambar 5.1 Perbandingan Ciphertext Entropy dan Index of Coincidence (D4 100KB)**  
![Perbandingan Entropy dan IC](figures/entropy_ic_d4.png)

Namun demikian, perbaikan distribusi frekuensi ini **bukan** diakibatkan oleh perubahan mekanisme substitusi enkripsi. Berdasarkan analisis teknis atas algoritma, *Graceful Tree Vigenère* pada dasarnya adalah *Vigenère Cipher standar*. Topologi graf dan pelabelan graceful murni digunakan sebagai *Pseudo-Random Number Generator* (PRNG) statis untuk membangkitkan *key_base*. 

Sebagai contoh, penelusuran pohon $B_{15}$ menghasilkan array kunci tetap berjumlah 15 elemen: `[0, 14, 1, 12, 5, 6, 13, 3, 10, 2, 7, 11, 8, 4, 9]`. Peningkatan nilai Entropi dan IC pada konfigurasi ini berbanding lurus dengan parameter matematika klasik Vigenère: **semakin panjang periode kunci yang digunakan (dalam hal ini, periode = 15), semakin rata distribusi huruf pada *ciphertext***. Algoritma Vigenère standar dengan string kunci sepanjang 15 karakter acak akan menghasilkan profil statistik yang ekuivalen dengan GT-$B_{15}$.

### 5.2 Diskusi Kritis Terhadap Rumusan Masalah
Walaupun pemanfaatan *graceful labeling* terbukti mampu menutupi jejak linguistik (*frequency analysis*) secara lebih baik berkat panjang periodenya, evaluasi kriptanalisis yang ketat menunjukkan batas kemampuannya. 

Merujuk pada analisis visual di Gambar 5.2 dan Gambar 5.3, parameter `Key Period Match Rate` menghasilkan nilai absolut 1.0 pada semua metode yang diuji. 

**Gambar 5.2 Indikator Kebocoran Periode Kunci (Period Leakage)**  
![Indikator Kebocoran Periode](figures/period_leakage_d4.png)

**Gambar 5.3 Indikator Serangan Kriptanalisis (Kasiski & Avalanche)**  
![Indikator Kriptanalisis](figures/cryptanalysis_indicators_d4.png)

Lebih jauh, simulasi serangan *chosen-plaintext* *(Tabel chosen_plaintext_leakage.csv)* mencontohkan bahwa ketika diberi *plaintext* "AAAAA...", *ciphertext* yang terbentuk akan membongkar *key_base* dari pohon graf itu sendiri. Ini mengonfirmasi bahwa setelah fase pembentukan *key_base* selesai, wujud struktural graf (pohon) hilang secara kriptografis; sifatnya bergeser menjadi kunci siklik biasa.

Metode ini mewarisi kelemahan bawaan Vigenère Cipher secara keseluruhan. Efek *avalanche* (`avalanche_propagation_span`) tertahan di nilai konstan 1.0; yang artinya pengubahan 1 bit pada *plaintext* hanya memengaruhi titik korespondensi di *ciphertext* tanpa memberikan daya difusi (*diffusion*) sama sekali. Waktu komputasi *(runtime)* dan memori juga tidak berbeda secara asimtotik ($O(N)$), yaitu berada di rentang efisien 31–36 ms (lihat Gambar 5.4 dan Gambar 5.5).

**Gambar 5.4 Skalabilitas Waktu Eksekusi (Runtime Scaling)**  
![Skalabilitas Waktu Eksekusi](figures/runtime_scaling.png)

**Gambar 5.5 Penggunaan Sumber Daya (Waktu dan Memori) pada D4 100KB**  
![Penggunaan Sumber Daya](figures/resource_usage_d4.png)

### 5.3 Keterbatasan Penelitian dan Rekomendasi Perbaikan
1. **Keterbatasan Kriptografis (Kerentanan Deterministik):** Implementasi kunci berbasis penelusuran pohon graf tidak memiliki elemen pengacakan dinamis *(stateful keystream)* pada saat enkripsi berjalan. Setelah periode kuncinya diketahui (menggunakan metode Kasiski), kunci efektif dapat dideduksi secara langsung.
2. **Keterbatasan Struktural:** Ruang kunci *(keyspace)* sangat terbatas bergantung pada ragam *graceful labeling* dari tipe pohon tertentu. 
3. **Rekomendasi Perbaikan:** Untuk mengamankan struktur kunci graf, algoritma masa depan wajib menerapkan hibridisasi. Urutan kunci dari *graceful tree* harus dioperasikan dalam mode rantai berumpan balik (misal: *Cipher Block Chaining* atau *Autokey*) sehingga sifat periodik dan siklik dari struktur graf dapat dihancurkan selama proses substitusi berlangsung.

---

## 6. Kesimpulan & Rekomendasi

### 6.1 Ringkasan Hasil Utama
Penelitian ini telah merancang, mengimplementasikan, dan mengevaluasi penerapan *Graceful Tree Graf* pada Vigenère Cipher. Eksperimen berbasis komputasi secara end-to-end membuktikan bahwa:
1. Pemanfaatan *graceful labeling* dan *preorder traversal* pada graf ($S_5, P_6, C_{10}, B_{15}$) berhasil diimplementasikan 100% sebagai generator kunci Vigenère.
2. GT-$B_{15}$ menghasilkan kualitas statistika (*Entropy* = 4.6953, IC = 0.0387) yang lebih baik dari Vigenère berperiode pendek (4 dan 11). Namun, hasil analisis kritis empiris memastikan bahwa perbaikan metrik statistik ini semata-mata dikarenakan oleh bertambahnya panjang efektif periode kunci (sepanjang $n$ simpul graf), bukan karena perubahan perilaku substitusi enkripsi secara fundamental.
3. GT-Vigenère mempertahankan kompleksitas efisien $O(N)$ dalam komputasi *runtime*. Namun, ia tetap menderita kerentanan kritis yang sama persis seperti Vigenère klasik, yakni kebocoran periode 100% dan kerentanan absolut terhadap *chosen-plaintext attack*.

### 6.2 Implikasi Penelitian
Implikasi paling mendasar dari riset ini adalah mengoreksi asumsi konseptual dalam penggunaan struktur graf pada kriptografi klasik. Teori graf dan *graceful labeling* sangat mumpuni sebagai *Pseudo-Random Number Generator* (PRNG) deterministik yang menambah kompleksitas *keyspace*, namun **tidak cukup** apabila diintegrasikan secara mentah (sebatas kunci siklik) pada sistem substitusi polialfabetik sederhana. Ketahanan terhadap analisis kriptologi modern tidak dapat dicapai hanya melalui optimasi *key generation* apabila fungsi intinya masih merupakan $C_i = (P_i + K_i) \mod 26$.

### 6.3 Arah Penelitian Lanjutan
Berdasarkan bukti empiris dan evaluasi keterbatasan yang objektif, maka direkomendasikan arah penelitian lanjutan berupa:
1. **Transisi ke Cipher Non-Periodik:** Menggunakan keluaran penelusuran graf sebagai benih awal (*seed*) untuk algoritma kunci aliran (*Stream Cipher*) dengan mekanisme umpan balik, menghindari repetisi siklik yang rentan analisis Kasiski.
2. **Kombinasi dengan Metode Difusi:** Mengintegrasikan model *graceful tree key* ini dengan mekanisme enkripsi transposisi (*permutation*) atau mode operasi modern untuk menciptakan efek *Avalanche* (*diffusion & confusion*).

---

## Daftar Pustaka

Balaraman, D., Veerasamy, M., & Balaji, V. (2021). An efficient cryptosystem using Playfair cipher together with graph labeling techniques. *Journal of Physics: Conference Series, 1964*(2), 022016. https://doi.org/10.1088/1742-6596/1964/2/022016

Bhat, D., K. N., M., & Broumi, S. (2024). Key generation in cryptography using radio path coloring. *IEEE Access, PP*, 1–1. https://doi.org/10.1109/ACCESS.2024.3392598

Gallian, J. A. (2021). A dynamic survey of graph labeling. *Electronic Journal of Combinatorics, 1*, DS6. https://doi.org/10.37236/27

Murugan, P., & Nagarajan, S. (2025). Geometric mean labeling in cryptography: A graph-based approach to enhanced security and performance. *Contemporary Mathematics*, 2698–2725. https://doi.org/10.37256/cm.6220256020

Pasaribu, M., Yundari, Y., & Ilyas, M. (2021). Graceful labeling and Skolem graceful labeling on the U-star graph and its application in cryptography. *Jambura Journal of Mathematics, 3*(2), 103–114. https://doi.org/10.34312/jjom.v3i2.9992

Prihandoko, A. C., Agustin, I. H., & Dafik, D. (2022). Stream-keys generation based on graph labeling for strengthening Vigenere encryption. *International Journal of Electrical and Computer Engineering (IJECE), 12*(4), 3960–3969. https://doi.org/10.11591/ijece.v12i4.pp3960-3969

Ranasinghe, R., Bandara, V., & Athapaththtu, A. M. S. L. K. (2025). Symmetric encryption using snake graphs and supermagic covering. *Journal of the National Science Foundation of Sri Lanka, 52*(4), 435–440. https://doi.org/10.4038/jnsfsr.v52i4.12196

Shruthy, V. N. J., & Maheswari, V. (2022). An efficient encryption process with graceful labeling – A hybrid approach. *AIP Conference Proceedings, 2385*(1), 130032. https://doi.org/10.1063/5.0071137

Shruthy, V., & Veerasamy, M. (2022). A hybrid combination of symmetric and asymmetric encryption technique with graph labeling. *AIP Conference Proceedings, 2516*, 120002. https://doi.org/10.1063/5.0108506

Anusha, K., Kumudakshi, K., & Dhanyashree, S. (2025). Secure message transmission using k-sequential labeling of digraphs. *Journal of Intelligent & Fuzzy Systems, 0*(0). https://doi.org/10.1177/18758967251346347

Stallings, W. (2017). *Cryptography and Network Security: Principles and Practice* (7th ed.). Pearson Education.

Weerarathna, M.D.M.C.P., Perera, A.A.I., & Ranasinghe, P.G.R.S. (2024). A Novel Encryption Algorithm using Skolem Graceful Labeling. *Proceedings of the Annual International Conference on Business Innovation (ICOBI 2023)*. University of Peradeniya, Sri Lanka.

Lee, S.M., & Shee, S.C. (1991). On Skolem Graceful Graphs. *Discrete Mathematics, 93*, 195–200.