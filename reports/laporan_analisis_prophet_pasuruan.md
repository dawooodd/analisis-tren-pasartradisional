# Analisis 1 Dekade Tren Pasar Tradisional Kabupaten & Kota Pasuruan (2013–2025) dengan Metode Facebook Prophet

**Sumber Data:** WebAPI Resmi Badan Pusat Statistik (Domain `3514` Kabupaten Pasuruan, `3575` Kota Pasuruan, `3500` Provinsi Jawa Timur) — Tabel Dinamis (`model/data`), Tabel Statis (`model/statictable`), dan 35 Publikasi Resmi (*Kabupaten/Kota Pasuruan Dalam Angka* 2015–2026 & *Statistik Potensi Desa* 2014–2025).  
**Metode:** Facebook Prophet (*Linear Trend + Manual COVID-19 Changepoints + Special Event/Holiday Regressors + Pre-COVID Counterfactual + Seasonal High-Frequency Prophet*) & Dekomposisi Penyebab Berbasis Regresi Ridge Terstandarisasi.

---

## 1. Ringkasan Eksekutif & Temuan Kunci

Pengambilan data bertahap dari WebAPI BPS selama satu dekade penuh (**2013–2025/2026**) serta pemodelan deret waktu **Facebook Prophet** mengungkapkan bahwa penyusutan pasar tradisional di **Kabupaten Pasuruan** dan **Kota Pasuruan** bukanlah penurunan linier biasa, melainkan **fenomena 2-fase**:

1. **Puncak Pandemi COVID-19 (2020–2021) adalah Pemicu Guncangan Akut Terbesar (~76%–77% dari kejatuhan awal) sekaligus Titik Patah Struktural (*Changepoint*):**
   - **PDRB Perdagangan Besar & Eceran (Kategori G, ADHK 2010)** Kabupaten Pasuruan terkontraksi **-9,35% YoY** di tahun 2020 (`Rp 10,74 T → Rp 9,73 T`), jatuh **-Rp 1,61 Triliun (-14,22%)** di bawah lintasan kontrafaktual Facebook Prophet tanpa pandemi. Hingga 2025, **total kerugian output perdagangan kumulatif mencapai Rp 7,91 Triliun** dan masih menyisakan luka permanen (*scarring*) **-9,74%** (`Recovery Rate = 0,70`).
   - **PDRB Perdagangan Kota Pasuruan** terkontraksi **-7,31% YoY** di tahun 2020 (`Rp 1,70 T → Rp 1,58 T`), jatuh **-Rp 222,0 Miliar (-12,33%)** di bawah kontrafaktual Prophet, dengan **kerugian kumulatif 2020–2025 sebesar Rp 1,16 Triliun** (`Recovery Rate = 0,77`).
   - **Total gabungan kerugian output perdagangan Kabupaten & Kota Pasuruan (2020–2025) mencapai Rp 9,08 Triliun.**
   - **Pedagang Pasar Tradisional Kota Pasuruan** (4 pasar utama: Pasar Besar, Kebonagung, Karangketug, Gadingrejo) mengalami patahan tren ekstrem tepat saat puncak gelombang Delta/PPKM 2021 (`changepoint delta = -0,999` pada Pedagang Los):
     - Total pedagang anjlok **-9,1% (-286 pedagang)** pada 2021 (`3.144 → 2.858`), dengan **77,0% (-220 pedagang)** dijelaskan langsung oleh komponen *holiday shock* COVID-19 Prophet, lalu terus tergerus hingga **2.703 pedagang di 2025 (-14,0% dari puncak 2020; -27,4% atau hilang 1.021 pedagang vs kontrafaktual Prophet `3.724`)**.
     - **Pedagang Los** (tulang punggung pasar rakyat harian) anjlok **-17,4%** di 2021 (`1.147 → 947`) dan menyusut total **-31,6% (-363 orang)** menjadi hanya **784 pedagang di 2025 (-47,8% vs kontrafaktual Prophet `1.502`)**. Unit sarana **Los fisik** ikut menyusut **-28,8%** dari `1.824` unit (2017) menjadi `1.298` unit (2024–2025).
   - **Bukti Fiskal (Retribusi Daerah pra-reklasifikasi UU HKPD 2024):** Realisasi retribusi daerah Kabupaten Pasuruan ambruk **-34,0%** pada 2020 (`Rp 51,89 M → Rp 34,24 M`) dan jatuh lebih dalam **-42,0%** pada puncak PPKM 2021 (`Rp 30,09 M`), sementara Kota Pasuruan turun **-11,3%** pada 2020 (`Rp 8,11 M → Rp 7,20 M`).

2. **Mengapa Pasar Tradisional Tidak Pernah Pulih Penuh Pasca-2021? (3 Penggerus Struktural Permanen):**
   - **Ekspansi Ritel Modern / Minimarket Berjaringan (29,0% porsi *shortfall* 1 dekade):** Berdasarkan PODES BPS 2014–2025, jumlah minimarket/swalayan di **Kabupaten Pasuruan** menembus **334 unit** pada 2025 (vs **138 pasar tradisional**, rasio **2,42 : 1**; cakupan desa berminimarket melonjak **+31,0%** dari `113` desa di 2018 ke `148` desa di 2025). Di **Kota Pasuruan**, minimarket melonjak **+36,8%** dari `57` unit (2014) menjadi **78 unit** (2025), sementara jumlah pasar tradisional stagnan/turun dari `13` menjadi **12 unit** (rasio **6,50 : 1**; `79,4%` kelurahan sudah berminimarket!). Korelasi dengan Pedagang Los mencapai **r = -0,707**.
   - **Disrupsi Digital & Belanja Online (28,3% porsi *shortfall* 1 dekade; r = -0,811 dengan Pedagang Los):** Berdasarkan Susenas BPS 2015–2023, rumah tangga pengakses internet melesat dari **33,9% → 84,9%** (Kab. Pasuruan) dan **57,6% → 93,4%** (Kota Pasuruan). Porsi pengguna internet yang berbelanja barang/jasa daring di Kota Pasuruan melompat ke **28,54% di 2023 (33,14% pada perempuan — 1 dari 3 perempuan belanja online!)** dengan `40,8%` mencari info produk secara daring.
   - **Tekanan Daya Beli Ganda & Inflasi (15,9% porsi *shortfall* 1 dekade):** Model Facebook Prophet bulanan pada **166 bulan inflasi Jawa Timur (2013–2026)** menunjukkan tekanan daya beli dua tahap: (i) permintaan beku selama COVID-19 (`rata-rata inflasi jatuh dari 3,72% ke 1,64%` di 2020–2021) dibarengi lonjakan pengangguran terbuka (`TPT 6,24%` Kab. & `6,33%` Kota), lalu (ii) kejutan inflasi pasca-kenaikan BBM yang memuncak di **6,80% YoY (September 2022)** sehingga memukul daya beli konsumen kelas menengah-bawah.

3. **Proyeksi Peringatan Dini Facebook Prophet (2026–2029, Skenario *Business-as-Usual*):**
   - Tanpa intervensi revitalisasi dan regulasi zonasi, Facebook Prophet memproyeksikan **Total Pedagang Pasar Kota Pasuruan** akan terus menyusut dari `2.703` (2025) menjadi **`2.016` orang di 2029** (interval 80%: `1.672–2.365`), dan **Pedagang Los** terancam anjlok ke **`465` orang di 2029** (interval 80%: `281–635`) — kehilangan hampir **60%** basis pedagang los dibanding 2020.
   - Sektor Perdagangan agregat (PDRB Kategori G) tetap tumbuh secara nominal/riil hingga 2029 (`Rp 15,15 T` di Kab. Pasuruan; `Rp 2,54 T` di Kota Pasuruan), namun pertumbuhannya **didominasi kanal modern & digital** — sebuah *paradoks pertumbuhan* di mana PDRB perdagangan naik sementara pedagang pasar rakyat menyusut.

---

## 2. Rekapitulasi Pengambilan Data Bertahap WebAPI BPS

Seluruh data diambil secara bertahap mengikuti batasan resmi WebAPI BPS v1 (wajib parameter `th`, maksimum 3 tahun per panggilan `model/data`, dan *rate-limiting* sopan dengan *exponential backoff*):

| Tahap | Sumber WebAPI BPS | Cakupan Data | Jumlah & Status |
| :--- | :--- | :--- | :--- |
| **Tahap 1** | `list/model/var`, `statictable`, `publication` (`/lang/ind`) | Pemindaian katalog domain `3514` (Kab. Pasuruan), `3575` (Kota Pasuruan), `3500` (Prov. Jatim) | `119 + 157 + 263` variabel dinamis; ratusan tabel statis & publikasi |
| **Tahap 2A** | `list/model/th` → `list/model/data` (chunk maks. 3 thn/call) | Batch 1 PODES, Batch 2 PDRB Tahunan & Triwulanan (2013–2026), Batch 3 Internet, TPT, Kemiskinan, Penduduk, Inflasi 166 bulan | **49/51 variabel** terambil lengkap (`data/interim/bps_dynamic/`) |
| **Tahap 2B** | `view/model/statictable` | Data pasar/pedagang Kota Pasuruan 2013–2017, PODES 2018, Akses Internet RT & Belanja Online Susenas 2015–2023 | **23/23 tabel statis** ter-parse bersih (`data/interim/bps_static/`) |
| **Tahap 2C** | `model/publication` → PDF Resmi BPS (`PyMuPDF`) | *Kabupaten Pasuruan Dalam Angka* (2015–2026), *Kota Pasuruan Dalam Angka* (2018–2026), *Statistik Potensi Desa* (2020–2025) | **35/35 PDF resmi** terunduh & tabel pasar/minimarket/retribusi terekstrak |

---

## 3. Data Empiris 1 Dekade (2013–2025)

### A. Perbandingan PDRB Perdagangan (Kategori G ADHK 2010), Daya Beli, & Digitalisasi

| Tahun | Kab. PDRB G (M Rp) | Kab. YoY (%) | Kab. Retribusi (M Rp) | Kab. Internet RT (%) | Kota PDRB G (M Rp) | Kota YoY (%) | Kota Pedagang Total | Kota Pedagang Los | Kota Internet RT (%) | Kota Belanja Online (%) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2013** | 7.583,7 | — | — | — | 1.210,7 | — | — | — | — | — |
| **2014** | 7.897,1 | +4,13% | — | — | 1.276,6 | +5,45% | — | — | — | — |
| **2015** | 8.322,3 | +5,38% | 46,81 | 33,86% | 1.342,1 | +5,13% | 2.656 | 849 | 57,59% | 14,54% |
| **2016** | 8.910,2 | +7,07% | 46,00 | — | 1.415,7 | +5,48% | 2.725 | 865 | — | 11,60% |
| **2017** | 9.552,7 | +7,21% | 41,35 | 25,69%* | 1.506,4 | +6,41% | 3.037 | 1.006 | 40,41%* | 17,38% |
| **2018** | 10.136,3 | +6,11% | 40,33 | 62,45% | 1.603,1 | +6,42% | 3.097 | 1.077 | 76,61% | — |
| **2019** | 10.738,4 | +5,94% | 51,89 | — | 1.702,1 | +6,17% | 3.086 | 1.111 | — | — |
| **2020** | **9.734,8** | **-9,35%** | **34,24** | 75,66% | **1.577,7** | **-7,31%** | 3.144 | 1.147 | 86,41% | 12,74% |
| **2021** | **10.618,7** | +9,08% | **30,09** | 77,40% | **1.675,0** | +6,17% | **2.858** | **947** | — | — |
| **2022** | 11.359,8 | +6,98% | 33,79 | 74,52% | 1.806,3 | +7,84% | 2.862 | 884 | 89,82% | 17,46% |
| **2023** | 12.013,6 | +5,76% | 39,40 | **84,94%** | 1.909,9 | +5,74% | 3.089 | 944 | **93,44%** | **28,54%** |
| **2024** | 12.554,9 | +4,51% | *(UU HKPD)* | — | 2.007,2 | +5,09% | **2.648** | **800** | — | — |
| **2025** | 12.976,1 | **+3,35%** | *(UU HKPD)* | — | 2.127,1 | +5,97% | **2.703** | **784** | — | — |

*\*Catatan metodologis transparan: (1) Susenas 2017 mengalami penyesuaian kuesioner akses internet; (2) Mulai 2024, reklasifikasi BLUD RSUD sesuai UU HKPD No. 1/2022 memindahkan akun Lain-lain PAD ke Retribusi Daerah sehingga seri fiskal konsisten dianalisis pada 2014–2023; (3) BPS Kabupaten Pasuruan tidak mempublikasikan jumlah pedagang per pasar pada edisi Dalam Angka 2020–2026 (Tabel 11.1 tertulis `...`), sehingga analisis fisik Kabupaten Pasuruan memanfaatkan PODES 2018, 2021, 2024, 2025 (24 kecamatan) yang dikombinasikan dengan PDRB Kategori G dan Retribusi Daerah.*

### B. Evaluasi Model Facebook Prophet & Proyeksi 2026–2029

| Model Facebook Prophet | MAPE | R² | Efek Holiday Puncak COVID | Changepoint Kritis | Aktual 2025 vs Kontrafaktual | Proyeksi BAU 2029 (80% CI) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **PDRB Perdagangan Kab. Pasuruan** | 0,62% | 0,9982 | `-Rp 1.227,3 M` (2020) | 2019–2020 (`δ = -0,364`) | `-Rp 1.399,5 M` (`-9,74%`, RR 0,70) | `Rp 15.151,9 M` (`14.236–15.907`) |
| **PDRB Perdagangan Kota Pasuruan** | 0,27% | 0,9996 | `-Rp 158,7 M` (2020) | 2019–2020 (`δ = -0,386`) | `-Rp 161,7 M` (`-7,06%`, RR 0,77) | `Rp 2.543,9 M` (`2.383–2.693`) |
| **Total Pedagang Pasar Kota Pasuruan** | 1,72% | 0,8489 | `-220,3` orang (2021) | 2018 & 2020 (`δ = -0,225`) | `-1.021` orang (`-27,4%`) | **`2.016` orang** (`1.672–2.365`) |
| **Pedagang Los Pasar Kota Pasuruan** | 1,84% | 0,9648 | `-123,7` orang (2021) | **2020 (`δ = -0,999`)** | **`-718` orang (`-47,8%`)** | **`465` orang** (`281–635`) |
| **PDRB Triwulanan (Kab / Kota, 18 Q)** | 0,00% / 0,48% | >0,99 | *(Musiman triwulanan)* | Siklus Q3–Q4 puncak | Amplitudo `Rp 538,8 M` / `Rp 39,5 M` | Laju moderat pasca-2026Q2 |

---

## 4. Peta Zona Merah: 6 Kecamatan Paling Tertekan Ritel Modern (PODES BPS 2025)

| Peringkat | Wilayah | Kecamatan | Pasar Tradisional | Minimarket / Swalayan | Rasio Minimarket : Pasar | Status Zona |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- |
| 1 | Kota Pasuruan | **Purworejo** | 2 | 31 | **15,5 : 1** | 🔴 Kritis (Zona Merah) |
| 2 | Kab. Pasuruan | **Wonorejo** | 1 | 11 | **11,0 : 1** | 🔴 Kritis (Zona Merah) |
| 3 | Kab. Pasuruan | **Purwosari** | 2 | 21 | **10,5 : 1** | 🔴 Kritis (Zona Merah) |
| 4 | Kota Pasuruan | **Bugulkidul** | 0 | 7 | **∞ (7 : 0)** | 🔴 Kritis (Zona Merah) |
| 5 | Kab. Pasuruan | **Sukorejo** | 3 | 21 | **7,0 : 1** | 🔴 Kritis (Zona Merah) |
| 6 | Kab. Pasuruan | **Pandaan** | 9 | 48 | **5,3 : 1** | 🔴 Kritis (Zona Merah) |
| 7 | Kota Pasuruan | **Panggungrejo** | 6 | 28 | **4,7 : 1** | 🟠 Tinggi (Tertekan) |
| 8 | Kab. Pasuruan | **Gondangwetan** | 3 | 13 | **4,3 : 1** | 🟠 Tinggi (Tertekan) |

---

## 5. Daftar Visualisasi & Infografis yang Dihasilkan

Seluruh grafik resolusi tinggi tersimpan di direktori `reports/figures/`:
1. [fig1_prophet_pdrb_covid_shock.png](file:///d:/PROJECT/analisis-tren-pasartradisional/reports/figures/fig1_prophet_pdrb_covid_shock.png) — Analisis Facebook Prophet PDRB Kategori G & *Permanent Scarring* Kab. vs Kota Pasuruan (2013–2029).
2. [fig2_prophet_pedagang_los_kota.png](file:///d:/PROJECT/analisis-tren-pasartradisional/reports/figures/fig2_prophet_pedagang_los_kota.png) — Analisis Facebook Prophet Penyusutan Pedagang Total, Pedagang Los, & Unit Los Pasar Kota Pasuruan (2015–2029).
3. [fig3_causal_drivers_covid_vs_structural.png](file:///d:/PROJECT/analisis-tren-pasartradisional/reports/figures/fig3_causal_drivers_covid_vs_structural.png) — Anatomi 4 Penyebab Penurunan: Guncangan Akut COVID-19 vs Erosi Struktural (Internet/E-Commerce, Minimarket, Retribusi).
4. [fig4_prophet_highfreq_and_kecamatan_risk.png](file:///d:/PROJECT/analisis-tren-pasartradisional/reports/figures/fig4_prophet_highfreq_and_kecamatan_risk.png) — Prophet Frekuensi Bulanan (166 Bulan Inflasi Jatim 2013–2026) & Peringkat Zona Merah 15 Kecamatan Pasuruan (PODES 2025).
5. [fig5_infografis_lengkap_pasar_pasuruan.png](file:///d:/PROJECT/analisis-tren-pasartradisional/reports/figures/fig5_infografis_lengkap_pasar_pasuruan.png) — Poster Infografis Lengkap 1 Lembar (Headline KPI, Kronologi 3 Babak, Mini-Grafik Prophet, Bobot 4 Penyebab, Zona Merah Kecamatan, & 4 Rekomendasi Aksi).
