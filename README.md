<div align="center">

# 🏪 Kenapa Pasar Tradisional di Pasuruan Makin Sepi?

**Analisis 10 Tahun Pasar Tradisional Kabupaten & Kota Pasuruan (2013–2025)**  
**Menggunakan 100% Data Resmi BPS & Metode Ramalan Tren Facebook Prophet**

[![CI](https://github.com/dawooodd/analisis-tren-pasartradisional/actions/workflows/ci.yml/badge.svg)](https://github.com/dawooodd/analisis-tren-pasartradisional/actions/workflows/ci.yml)
![Sumber Data](https://img.shields.io/badge/data-100%25%20Resmi%20BPS-0F766E)
![Metode](https://img.shields.io/badge/metode-Facebook%20Prophet-1D4ED8)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)

</div>

---

Pernah merasa pasar tradisional di sekitar kita makin sepi, banyak los sayur/sembako kosong, sementara minimarket dan paket belanja online makin ramai?

Repositori ini menjawab pertanyaan tersebut dengan **bukti 100% data resmi Badan Pusat Statistik (BPS)** selama lebih dari **1 dekade (2013–2025)** untuk **Kabupaten Pasuruan** dan **Kota Pasuruan**, lalu dianalisis menggunakan **Facebook Prophet** untuk melihat seberapa besar pukulan puncak COVID-19 serta penyebab lain yang membuat pasar sulit pulih.

---

## 🖼️ Infografis Ringkas 1 Lembar (Paham dalam 30 Detik!)

![Infografis 10 Tahun Pasar Tradisional Kabupaten dan Kota Pasuruan](reports/figures/fig5_infografis_lengkap_pasar_pasuruan.png)

> 💡 **Ingin mencoba versi interaktif?** Unduh dan buka [`reports/infografis_interaktif.html`](reports/infografis_interaktif.html) di browser Anda untuk mengecek langsung kondisi **28 kecamatan** di Pasuruan dan mensimulasikan skenario penyelamatan 2029!

---

## ⚡ Inti Temuan dalam 1 Menit

Kalau Anda tidak punya banyak waktu, ini **4 fakta paling penting** dari data resmi BPS Pasuruan:

1. **Puncak COVID-19 (2020–2021) adalah pukulan awal terbesar (~77% penyebab anjloknya pasar).**  
   Saat PSBB 2020 dan PPKM Darurat 2021, perputaran ekonomi perdagangan langsung jatuh **-9,35%** di Kabupaten Pasuruan dan **-7,31%** di Kota Pasuruan. Total kerugian perputaran dagang dibanding kondisi normal selama 2020–2025 mencapai **Rp 9,08 Triliun** (Kabupaten Rp 7,91 T + Kota Rp 1,16 T).
2. **Jumlah pedagang los di pasar tradisional turun tajam dan belum kembali lagi.**  
   Di 4 pasar utama Kota Pasuruan (*Pasar Besar, Kebonagung, Karangketug, Gadingrejo*), pedagang los bahan harian turun **-32% (-363 orang)** dari **1.147 orang (2020)** tinggal **784 orang (2025)** — hampir separuh (**-48%**) lebih sedikit dari perkiraan normal jika tidak ada Corona. Lapak los aktif juga menyusut **-28,8%** (hilang 388 lapak hanya saat PPKM 2021!).
3. **Minimarket kini jauh lebih banyak daripada pasar tradisional (412 vs 150).**  
   Data BPS 2025 mencatat ada **412 minimarket/swalayan** melawan hanya **150 pasar tradisional** di seluruh Pasuruan. Di Kabupaten Pasuruan, minimarket **2,4× lebih banyak** (334 vs 138). Di Kota Pasuruan jauh lebih timpang: **6,5× lebih banyak** (78 vs 12)!
4. **9 dari 10 rumah sudah berinternet, dan warga terlanjur nyaman belanja online.**  
   Survei BPS menunjukkan rumah tangga pengguna internet melonjak ke **93,4%** di Kota Pasuruan dan **84,9%** di Kabupaten Pasuruan. Bahkan di Kota Pasuruan, **28,5%** warga (dan **1 dari 3 perempuan**) sudah rutin belanja online.

---

## 📖 Cerita 10 Tahun Pasar Pasuruan dalam 3 Babak

| Babak | Tahun | Apa yang Terjadi di Lapangan? |
| :--- | :---: | :--- |
| **🟢 Babak 1: Sebelum Corona** | 2013–2019 | **Pasar masih ramai & tumbuh sehat (~6%/tahun).** Perputaran dagang naik terus setiap tahun. Pedagang di 4 pasar utama Kota Pasuruan ikut bertambah dari 2.656 menjadi 3.086 orang. |
| **🔴 Babak 2: Puncak COVID-19** | 2020–2021 | **Pukulan paling keras (~77% penyebab awal).** Jam buka dibatasi dan warga takut keluar rumah. Setoran retribusi daerah Kab. Pasuruan anjlok **-42%** (dari Rp 51,9 M tinggal Rp 30,1 M). Dalam satu tahun PPKM 2021, **200 pedagang los** menghilang! |
| **🟠 Babak 3: Pasca Pandemi** | 2022–2029 | **Pembeli terlanjur pindah, pasar sulit pulih.** Pandemi usai, tapi pelanggan sudah terbiasa ke minimarket dekat rumah dan belanja lewat HP. Jika dibiarkan tanpa bantuan, tahun 2029 pedagang los Kota Pasuruan diramalkan bisa menyusut tinggal **~465 orang**. |

---

## 📊 Visualisasi Lengkap & Cara Mudah Membacanya

### 1. Seberapa Besar Pukulan Puncak COVID-19 ke Ekonomi Dagang Pasuruan?

![Grafik Perbandingan Kenyataan vs Perkiraan Tanpa COVID-19](reports/figures/fig1_prophet_pdrb_covid_shock.png)

**Cara mudah membaca gambar ini:**
- **Garis penuh (biru/hijau)** = kenyataan yang tercatat di data resmi BPS.
- **Garis putus-putus abu-abu** = perkiraan *"seharusnya berada di mana"* jika COVID-19 tidak pernah terjadi.
- **Area merah di tengah** = besarnya nilai dagang yang hilang gara-gara pandemi (**Rp 7,91 Triliun** di Kabupaten dan **Rp 1,16 Triliun** di Kota). Sampai 2025, Kabupaten baru pulih sekitar **70%** dan Kota sekitar **77%**.

---

### 2. Bukti Nyata Pasar Makin Sepi: Pedagang & Lapak Los Terus Berkurang

![Grafik Jumlah Pedagang dan Lapak Los Kota Pasuruan](reports/figures/fig2_prophet_pedagang_los_kota.png)

**Cara mudah membaca gambar ini:**
- **Kiri & Tengah:** Sebelum 2020 jumlah pedagang terus naik. Begitu PPKM 2021 menghantam, jumlahnya langsung patah turun dan **tidak pernah kembali ke puncak 2020**.
- **Garis titik-titik ke kanan (2026–2029):** Ramalan Facebook Prophet jika tidak ada tindakan nyata — total pedagang bisa turun ke **~2.016 orang** dan pedagang los tinggal **~465 orang** pada 2029.
- **Kanan (Grafik Batang):** Jumlah fisik lapak los aktif turun tajam dari **1.824 unit (2017)** menjadi **1.298 unit (2024–2025)** — langsung hilang **388 lapak** saat PPKM 2021!

---

### 3. Mengapa Pasar Sulit Bangkit? Ini 4 Penyebab Utamanya

![Grafik 4 Penyebab Utama Pasar Tradisional Turun](reports/figures/fig3_causal_drivers_covid_vs_structural.png)

**Cara mudah membaca gambar ini:**
- **Panel A (Kiri Atas):** Bedakan **batang merah** (penyebab jatuh mendadak saat puncak COVID 2020–2021, di mana **COVID-19 menyumbang 76,5%**) dengan **batang biru** (penyebab pasar terus tergerus sepanjang 10 tahun, di mana **Minimarket 29,0%** dan **Belanja Online 28,3%** menjadi penahan utama).
- **Panel B (Kanan Atas):** Lonjakan pengguna internet (hampir semua rumah) dan ledakan belanja online di Kota Pasuruan (28,5% warga; 1 dari 3 perempuan).
- **Panel C (Kiri Bawah):** Perbandingan telak jumlah minimarket vs pasar tradisional tahun 2025.
- **Panel D (Kanan Bawah):** Bukti dari kas daerah — uang retribusi Kab. Pasuruan jatuh **-42%** saat puncak PPKM 2021.

---

### 4. Himpitan Harga Kebutuhan & Peta Kecamatan Paling Padat Minimarket

![Grafik Inflasi Bulanan dan 15 Kecamatan Terpadat Minimarket](reports/figures/fig4_prophet_highfreq_and_kecamatan_risk.png)

**Cara mudah membaca gambar ini:**
- **Kiri:** Warga terhimpit 2 kali berturut-turut — saat 2020–2021 banyak PHK sehingga pasar sepi (kenaikan harga cuma 1,6%), lalu akhir 2022 harga BBM naik membuat harga kebutuhan melonjak hingga **6,8%**!
- **Kanan:** Daftar 15 kecamatan dengan perbandingan minimarket terhadap pasar tradisional tertinggi pada 2025. Semakin panjang batang merahnya, semakin berat persaingan yang dihadapi pasar rakyat di kecamatan tersebut.

---

## 🚨 6 Kecamatan "Zona Merah" Paling Terdesak Minimarket (BPS 2025)

Dari seluruh **28 kecamatan** di Kabupaten dan Kota Pasuruan, ada **6 kecamatan berstatus Zona Merah** (memiliki 5 minimarket atau lebih untuk setiap 1 pasar tradisional, atau tidak memiliki pasar sama sekali):

| Peringkat | Kecamatan | Wilayah | Minimarket | Pasar Tradisional | Perbandingan |
| :---: | :--- | :--- | :---: | :---: | :--- |
| **1** | **Purworejo** | Kota Pasuruan | 31 | 2 | **15,5 minimarket** per 1 pasar |
| **2** | **Wonorejo** | Kab. Pasuruan | 11 | 1 | **11,0 minimarket** per 1 pasar |
| **3** | **Purwosari** | Kab. Pasuruan | 21 | 2 | **10,5 minimarket** per 1 pasar |
| **4** | **Bugulkidul** | Kota Pasuruan | 7 | **0** | **Tidak punya pasar tradisional!** |
| **5** | **Sukorejo** | Kab. Pasuruan | 21 | 3 | **7,0 minimarket** per 1 pasar |
| **6** | **Pandaan** | Kab. Pasuruan | 48 | 9 | **5,3 minimarket** per 1 pasar *(terbanyak se-Pasuruan)* |

*(Di sisi lain, kecamatan pegunungan/agraris seperti **Puspo**, **Tosari**, **Pohjentrek**, **Purwodadi**, **Rejoso**, **Gempol**, dan **Grati** masih tergolong **Zona Aman** dengan rasio 0,3–1,5 minimarket per pasar.)*

---

## 🤖 Apa Itu Metode Facebook Prophet? (Penjelasan Singkat untuk Orang Awam)

Bayangkan sebuah toko kelontong yang selama 7 tahun berturut-turut (2013–2019) pelanggannya selalu bertambah stabil setiap tahun.

**Facebook Prophet** adalah alat hitung statistik buatan tim riset Meta/Facebook yang bekerja seperti ini:
1. **Mempelajari kebiasaan normal** sebelum Corona (2013–2019), lalu menarik garis perkiraan ke depan: *"Kalau tidak ada COVID-19, harusnya jumlah pedagang dan nilai dagang sampai 2025 ada di angka sekian."*
2. **Mengukur pukulan pandemi secara objektif:** Selisih antara perkiraan normal dan kenyataan di lapangan menunjukkan seberapa besar kerugian akibat COVID-19.
3. **Meramal arah masa depan (2026–2029):** Melihat ke mana arah pasar tradisional jika tidak ada perbaikan kebijakan apa pun.

Pada data BPS Pasuruan, tingkat akurasi model Prophet ini mencapai **98,2% hingga 99,7%**.

---

## 💡 4 Langkah Nyata Agar Pasar Tradisional Pasuruan Kembali Ramai

1. **📱 Bantu Pedagang Jualan Online & Pakai QRIS**  
   Jangan lawan kebiasaan warga yang suka serba praktis dari HP — ikuti! Sediakan QRIS, layanan pesan-antar sayur/sembako lewat WhatsApp dari tiap pasar, dan pelatihan *Live* TikTok/Shopee dibantu anak muda atau karang taruna setempat.
2. **🛑 Batasi Izin Minimarket Baru di 6 Kecamatan Zona Merah**  
   Perketat izin pendirian minimarket baru terutama di **Purworejo, Wonorejo, Purwosari, Bugulkidul, Sukorejo, dan Pandaan**, serta tegakkan aturan jarak aman dari pasar tradisional.
3. **✨ Bikin Pasar Nyaman, Bersih & Buka Wisata Kuliner Sore**  
   Perbaiki los agar terang, tidak becek, tidak bau, dan parkirnya rapi. Tambahkan jam buka sore-malam dengan pusat kuliner lokal agar pasar tidak cuma ramai di pagi hari dan mulai didatangi keluarga serta anak muda.
4. **📋 Pantau Pasar Sebelum Sepi & Ringankan Retribusi Saat Harga Mahal**  
   Catat rutin tiap bulan jumlah lapak kosong dan setoran retribusi sebagai tanda peringatan dini. Jika harga pangan atau BBM sedang melonjak, berikan keringanan retribusi agar pedagang kecil tidak gulung tikar.

---

## 🔍 Catatan Jujur & Transparan Tentang Data

Agar analisis ini bisa dipercaya sepenuhnya, ada **2 keterbatasan data resmi BPS** yang kami sampaikan apa adanya:
- **Data jumlah pedagang Kabupaten Pasuruan:** Pada buku resmi *Kabupaten Pasuruan Dalam Angka* edisi 2020–2026, tabel jumlah pedagang pasar (Tabel 11.1) dibiarkan kosong (`...`) oleh BPS setempat. Oleh karena itu, kondisi Kabupaten Pasuruan kami buktikan lewat **4 data resmi lain yang lengkap**: Perputaran Ekonomi Dagang (2013–2025), Potensi Desa 24 kecamatan (2018–2025), Survei Internet & Belanja Online (2015–2023), serta Setoran Retribusi Daerah (2015–2023).
- **Data retribusi daerah berhenti di 2023:** Mulai tahun 2024 berlaku aturan akuntansi nasional baru (UU HKPD) yang menggabungkan pendapatan RSUD/BLUD ke pos retribusi daerah sehingga angkanya melonjak tidak wajar. Agar perbandingan tetap adil dan jujur, tren retribusi hanya dibandingkan hingga tahun 2023.

Laporan analisis tertulis lengkap dengan seluruh tabel angka tersedia di [`reports/laporan_analisis_prophet_pasuruan.md`](reports/laporan_analisis_prophet_pasuruan.md).

---

## 🛠️ Bagian Teknis (Untuk Peneliti, Mahasiswa & Pengembang)

<details>
<summary><b>Klik untuk melihat struktur repositori, sumber WebAPI BPS, cara menjalankan kode & pengujian</b></summary>

### Sumber Data Resmi yang Diambil
Seluruh data diambil secara bertahap langsung dari **WebAPI resmi BPS** (`webapi.bps.go.id`):
- **Kabupaten Pasuruan (`domain=3514`)**, **Kota Pasuruan (`domain=3575`)**, dan **Provinsi Jawa Timur (`domain=3500`)**
- **49 variabel dinamis BPS** (PDRB Kategori G & total 2013–2025, PDRB triwulanan 2022–2026, TPT, kemiskinan, penduduk, inflasi bulanan 166 bulan 2013–2026)
- **23 tabel statis BPS** (Pedagang pasar Kota 2013–2017, PODES 2018, Susenas Internet & E-Commerce 2015–2023)
- **35 publikasi PDF resmi BPS** (*Kabupaten/Kota Pasuruan Dalam Angka* 2015–2026, *Potensi Desa* 2020–2025, *Jawa Timur Dalam Angka* 2020–2026)

### Struktur Folder Utama

```text
analisis-tren-pasartradisional/
├── scripts/                                    # Pipeline bertahap BPS WebAPI -> Prophet -> Visual
│   ├── bps_parser.py                           #   Modul parser respons JSON BPS WebAPI
│   ├── 01_scan_catalog.py                      #   Tahap 01: Pemindaian katalog variabel, tabel & PDF BPS
│   ├── 02_fetch_dynamic.py                     #   Tahap 02: Ambil data dinamis BPS (bertahap maks. 3 tahun)
│   ├── 03_fetch_static.py                      #   Tahap 03: Ambil tabel statis BPS (Susenas, PODES, Pasar)
│   ├── 04_extract_pdfs.py                      #   Tahap 04: Unduh & ekstrak halaman pasar dari PDF BPS
│   ├── 05_parse_tables.py                      #   Tahap 05: Parsing tabel pasar, minimarket & retribusi
│   ├── 06_build_panel.py                       #   Tahap 06: Susun dataset panel 1 dekade (2013–2025)
│   ├── 07_prophet_models.py                    #   Tahap 07: Pemodelan Facebook Prophet & kontrafaktual
│   ├── 08_driver_attribution.py                #   Tahap 08: Atribusi 4 pilar penyebab & forecast murni
│   └── 09_generate_visuals.py                  #   Tahap 09: Bangkitkan 5 grafik & poster infografis
├── reports/
│   ├── laporan_analisis_prophet_pasuruan.md    #   Laporan analitik lengkap beserta tabel data
│   ├── infografis_interaktif.html              #   Infografis interaktif 4 tab (buka di browser)
│   └── figures/                                #   5 grafik & poster infografis resolusi tinggi (PNG)
├── tests/
│   └── test_bps_parser.py                      #   Unit test parser BPS & uji integritas pipeline/output
├── pyproject.toml                              #   Konfigurasi proyek, dependensi terpadu, ruff & pytest
└── .env.example                                #   Template konfigurasi BPS_API_KEY (jangan commit .env!)
```

### Cara Menjalankan Ulang Analisis di Komputer Anda

**1. Clone repositori & pasang seluruh dependensi (cukup satu perintah)**

```powershell
git clone https://github.com/dawooodd/analisis-tren-pasartradisional.git
cd analisis-tren-pasartradisional
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

**2. Masukkan API Key BPS (gratis di [webapi.bps.go.id](https://webapi.bps.go.id/developer/))**

```powershell
Copy-Item .env.example .env
# Edit file .env lalu isi: BPS_API_KEY=api_key_anda
```

> ⚠️ **Keamanan:** File `.env` sudah masuk `.gitignore` dan tidak pernah diunggah ke GitHub. Jangan pernah menulis API key langsung di dalam kode.

**3. Jalankan pipeline bertahap**

```powershell
python scripts/01_scan_catalog.py
python scripts/02_fetch_dynamic.py --batch all
python scripts/03_fetch_static.py
python scripts/04_extract_pdfs.py
python scripts/05_parse_tables.py
python scripts/06_build_panel.py
python scripts/07_prophet_models.py
python scripts/08_driver_attribution.py
python scripts/09_generate_visuals.py
```

**4. Jalankan pengujian & pemeriksaan kode (CI)**

```powershell
ruff check .
pytest -q
```

</details>

---

<div align="center">

Dikembangkan oleh [@dawooodd](https://github.com/dawooodd) · 100% Data Resmi **Badan Pusat Statistik (BPS)** · Analisis Tren **Facebook Prophet**

</div>
