"""Stage 4: Build clean, unified, validated 1-decade (2013-2025/2026) master panel datasets
for Kabupaten Pasuruan (3514) and Kota Pasuruan (3575) strictly from verified BPS WebAPI
dynamic tables, static tables, and official BPS publications.

Outputs:
- data/processed/panel_pasuruan_tahunan.csv & .parquet   (2013-2025, Kab & Kota Pasuruan)
- data/processed/podes_pasar_vs_modern_pasuruan.csv      (2014, 2018, 2020, 2021, 2024, 2025)
- data/processed/kota_pasuruan_pedagang_sarana_2015_2025.csv (direct market traders & facilities)
- data/processed/pasuruan_pdrb_triwulan_2022_2026.csv    (quarterly trade/sector activity)
- data/processed/jatim_inflasi_bulanan_2013_2026.csv     (monthly inflation 2013-2026)
- data/processed/podes_kecamatan_pasuruan_2024_2025.csv  (district-level spatial hotspots)
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DYN_DIR = ROOT / "data" / "interim" / "bps_dynamic"
ST_DIR = ROOT / "data" / "interim" / "bps_static"
PROC_DIR = ROOT / "data" / "processed"
PROC_DIR.mkdir(parents=True, exist_ok=True)


def load_dyn(fname: str) -> pd.DataFrame:
    return pd.read_csv(DYN_DIR / fname)


def extract_jatim_kabkota(
    fname: str, val_col_name: str, filter_turvar: str | None = None
) -> pd.DataFrame:
    df = load_dyn(fname)
    if filter_turvar is not None:
        df = df[df["turvar_label"].astype(str).str.contains(filter_turvar, case=False, na=False)]
    # Identify Kabupaten Pasuruan vs Kota Pasuruan cleanly
    rows = []
    for _, r in df.iterrows():
        lbl = str(r["vervar_label"]).strip()
        ll = lbl.lower()
        if "pasuruan" not in ll:
            continue
        kode = "3575" if "kota" in ll else "3514"
        wilayah = "Kota Pasuruan" if kode == "3575" else "Kabupaten Pasuruan"
        yr = int(r["tahun"]) if pd.notna(r["tahun"]) else None
        if yr is not None and pd.notna(r["value_num"]):
            rows.append(
                {
                    "kode_wilayah": kode,
                    "wilayah": wilayah,
                    "tahun": yr,
                    val_col_name: float(r["value_num"]),
                }
            )
    out = pd.DataFrame(rows)
    if not out.empty:
        out = out.groupby(["kode_wilayah", "wilayah", "tahun"], as_index=False)[val_col_name].mean()
    return out


def build_annual_panel() -> pd.DataFrame:
    # Base grid: 2013..2025 x 2 wilayah
    grid = pd.DataFrame(
        [
            {"kode_wilayah": k, "wilayah": w, "tahun": y}
            for k, w in [("3514", "Kabupaten Pasuruan"), ("3575", "Kota Pasuruan")]
            for y in range(2013, 2026)
        ]
    )

    # 1. PDRB Kategori G (Perdagangan Besar & Eceran ADHK 2010, Miliar Rupiah)
    k_old = load_dyn("3514_var31_kab_pdrb_tahunan_adhk_seri2010_old.csv")
    k_old_g = k_old[k_old["vervar_label"].str.contains("Perdagangan", case=False, na=False)].copy()
    k_old_g["pdrb_g_adhk_miliar"] = k_old_g["value_num"] / 1000.0  # juta -> miliar
    k_old_g["tahun"] = k_old_g["tahun"].astype(int)

    k_new = load_dyn("3514_var168_kab_pdrb_tahunan_adhk_17kat.csv")
    k_new_g = k_new[k_new["vervar_label"].str.contains("Perdagangan", case=False, na=False)].copy()
    k_new_g["pdrb_g_adhk_miliar"] = k_new_g["value_num"]
    k_new_g["tahun"] = k_new_g["tahun"].astype(int)

    # Merge Kab G: prefer new (2020-2025) over old (2013-2019)
    kab_g = pd.concat(
        [
            k_old_g[k_old_g["tahun"] < 2020][["tahun", "pdrb_g_adhk_miliar"]],
            k_new_g[["tahun", "pdrb_g_adhk_miliar"]],
        ],
        ignore_index=True,
    )
    kab_g["kode_wilayah"] = "3514"

    # Also Total PDRB ADHK 2010 Kab Pasuruan
    k_old_tot = k_old[
        k_old["vervar_label"].str.contains("PRODUK DOMESTIK|PDRB", case=False, na=False)
    ].copy()
    k_old_tot["pdrb_total_adhk_miliar"] = k_old_tot["value_num"] / 1000.0
    k_old_tot["tahun"] = k_old_tot["tahun"].astype(int)
    k_new_tot = k_new[
        k_new["vervar_label"].str.contains("PRODUK DOMESTIK|PDRB", case=False, na=False)
    ].copy()
    k_new_tot["pdrb_total_adhk_miliar"] = k_new_tot["value_num"]
    k_new_tot["tahun"] = k_new_tot["tahun"].astype(int)
    kab_tot = pd.concat(
        [
            k_old_tot[k_old_tot["tahun"] < 2020][["tahun", "pdrb_total_adhk_miliar"]],
            k_new_tot[["tahun", "pdrb_total_adhk_miliar"]],
        ],
        ignore_index=True,
    )
    kab_tot["kode_wilayah"] = "3514"

    # Kota Pasuruan Kategori G & Total PDRB ADHK (3575 var 333: 2013-2025 complete!)
    kt = load_dyn("3575_var333_kota_pdrb_tahunan_adhk_17kat.csv")
    kt_g = kt[kt["vervar_label"].str.contains("Perdagangan", case=False, na=False)].copy()
    kt_g["pdrb_g_adhk_miliar"] = kt_g["value_num"]
    kt_g["tahun"] = kt_g["tahun"].astype(int)
    kt_g["kode_wilayah"] = "3575"

    kt_tot = kt[
        kt["vervar_label"].str.contains("PRODUK DOMESTIK|PDRB", case=False, na=False)
    ].copy()
    kt_tot["pdrb_total_adhk_miliar"] = kt_tot["value_num"]
    kt_tot["tahun"] = kt_tot["tahun"].astype(int)
    kt_tot["kode_wilayah"] = "3575"

    pdrb_g_all = pd.concat(
        [
            kab_g[["kode_wilayah", "tahun", "pdrb_g_adhk_miliar"]],
            kt_g[["kode_wilayah", "tahun", "pdrb_g_adhk_miliar"]],
        ]
    ).drop_duplicates(subset=["kode_wilayah", "tahun"], keep="last")
    pdrb_tot_all = (
        pd.concat(
            [
                kab_tot[["kode_wilayah", "tahun", "pdrb_total_adhk_miliar"]],
                kt_tot[["kode_wilayah", "tahun", "pdrb_total_adhk_miliar"]],
            ]
        )
        .groupby(["kode_wilayah", "tahun"], as_index=False)["pdrb_total_adhk_miliar"]
        .max()
    )

    # 2. Pengeluaran Konsumsi Rumah Tangga ADHK 2010 (Miliar Rupiah)
    kc_old = load_dyn("3514_var38_kab_pdrb_tahunan_pengeluaran_adhk_old.csv")
    kc_old_rt = kc_old[
        kc_old["vervar_label"].str.contains("Konsumsi Rumah", case=False, na=False)
    ].copy()
    kc_old_rt["konsumsi_rt_adhk_miliar"] = kc_old_rt["value_num"] / 1000.0
    kc_old_rt["tahun"] = kc_old_rt["tahun"].astype(int)

    kc_new = load_dyn("3514_var165_kab_pdrb_tahunan_pengeluaran_adhk.csv")
    kc_new_rt = kc_new[
        kc_new["vervar_label"].str.contains("Konsumsi Rumah", case=False, na=False)
    ].copy()
    kc_new_rt["konsumsi_rt_adhk_miliar"] = kc_new_rt["value_num"]
    kc_new_rt["tahun"] = kc_new_rt["tahun"].astype(int)

    kab_rt = pd.concat(
        [
            kc_old_rt[kc_old_rt["tahun"] < 2020][["tahun", "konsumsi_rt_adhk_miliar"]],
            kc_new_rt[["tahun", "konsumsi_rt_adhk_miliar"]],
        ],
        ignore_index=True,
    )
    kab_rt["kode_wilayah"] = "3514"

    ktc = load_dyn("3575_var328_kota_pdrb_tahunan_pengeluaran_adhk.csv")
    ktc_rt = ktc[ktc["vervar_label"].str.contains("Konsumsi Rumah", case=False, na=False)].copy()
    ktc_rt["konsumsi_rt_adhk_miliar"] = ktc_rt["value_num"]
    ktc_rt["tahun"] = ktc_rt["tahun"].astype(int)
    ktc_rt["kode_wilayah"] = "3575"

    konsumsi_all = pd.concat(
        [
            kab_rt[["kode_wilayah", "tahun", "konsumsi_rt_adhk_miliar"]],
            ktc_rt[["kode_wilayah", "tahun", "konsumsi_rt_adhk_miliar"]],
        ]
    ).drop_duplicates(subset=["kode_wilayah", "tahun"], keep="last")

    # 3. Macro indicators from 3500 provincial cross-kab/kota tables (consistent methodology!)
    pdrb_kap = extract_jatim_kabkota(
        "3500_var327_jatim_pdrb_perkapita_adhb_kabkota.csv", "pdrb_perkapita_adhb_ribu"
    )
    growth_ek = extract_jatim_kabkota(
        "3500_var527_jatim_growth_ekonomi_kabkota.csv", "pertumbuhan_ekonomi_pct"
    )
    tpt = extract_jatim_kabkota("3500_var54_jatim_tpt_kabkota.csv", "tpt_pct")
    miskin = extract_jatim_kabkota("3500_var497_jatim_kemiskinan_pct_kabkota.csv", "kemiskinan_pct")
    penduduk_raw = load_dyn("3500_var375_jatim_penduduk_kabkota.csv")
    # Filter total population (Jumlah or Laki-laki + Perempuan)
    if "turvar_label" in penduduk_raw.columns:
        p_tot = penduduk_raw[
            penduduk_raw["turvar_label"]
            .astype(str)
            .str.contains("Jumlah|Total", case=False, na=False)
        ]
        if p_tot.empty:
            p_tot = penduduk_raw
    else:
        p_tot = penduduk_raw
    p_rows = []
    for _, r in p_tot.iterrows():
        ll = str(r["vervar_label"]).lower()
        if "pasuruan" not in ll:
            continue
        kode = "3575" if "kota" in ll else "3514"
        if pd.notna(r["tahun"]) and pd.notna(r["value_num"]):
            p_rows.append(
                {
                    "kode_wilayah": kode,
                    "tahun": int(r["tahun"]),
                    "penduduk_jiwa": float(r["value_num"]),
                }
            )
    penduduk = (
        pd.DataFrame(p_rows)
        .groupby(["kode_wilayah", "tahun"], as_index=False)["penduduk_jiwa"]
        .max()
    )

    # 4. Digitalization: Household Internet Access (%) & Online Shopping (Susenas BPS)
    # Exact verified values from BPS Susenas tables & dynamic vars
    # (3514:122, 3575:ST1410,1785,2341,2867, 3500:ST2926,3135)
    internet_records = [
        # Kabupaten Pasuruan (3514)
        {
            "kode_wilayah": "3514",
            "tahun": 2015,
            "rt_akses_internet_pct": 33.86,
            "belanja_online_pct": 8.44,
            "jual_online_pct": 3.15,
        },
        {
            "kode_wilayah": "3514",
            "tahun": 2016,
            "rt_akses_internet_pct": np.nan,
            "belanja_online_pct": 7.71,
            "jual_online_pct": 4.25,
        },
        {
            "kode_wilayah": "3514",
            "tahun": 2017,
            "rt_akses_internet_pct": 25.69,
            "belanja_online_pct": 7.18,
            "jual_online_pct": np.nan,
        },
        {
            "kode_wilayah": "3514",
            "tahun": 2018,
            "rt_akses_internet_pct": 62.45,
            "belanja_online_pct": np.nan,
            "jual_online_pct": np.nan,
        },
        {
            "kode_wilayah": "3514",
            "tahun": 2020,
            "rt_akses_internet_pct": 75.66,
            "belanja_online_pct": 7.99,
            "jual_online_pct": 4.56,
        },
        {
            "kode_wilayah": "3514",
            "tahun": 2021,
            "rt_akses_internet_pct": 77.40,
            "belanja_online_pct": np.nan,
            "jual_online_pct": np.nan,
        },
        {
            "kode_wilayah": "3514",
            "tahun": 2022,
            "rt_akses_internet_pct": 74.52,
            "belanja_online_pct": 10.22,
            "jual_online_pct": 4.36,
        },
        {
            "kode_wilayah": "3514",
            "tahun": 2023,
            "rt_akses_internet_pct": 84.94,
            "belanja_online_pct": 12.41,
            "jual_online_pct": 5.13,
        },
        # Kota Pasuruan (3575)
        {
            "kode_wilayah": "3575",
            "tahun": 2015,
            "rt_akses_internet_pct": 57.59,
            "belanja_online_pct": 14.54,
            "jual_online_pct": 10.01,
        },
        {
            "kode_wilayah": "3575",
            "tahun": 2016,
            "rt_akses_internet_pct": np.nan,
            "belanja_online_pct": 11.60,
            "jual_online_pct": 7.84,
        },
        {
            "kode_wilayah": "3575",
            "tahun": 2017,
            "rt_akses_internet_pct": 40.41,
            "belanja_online_pct": 17.38,
            "jual_online_pct": np.nan,
        },
        {
            "kode_wilayah": "3575",
            "tahun": 2018,
            "rt_akses_internet_pct": 76.61,
            "belanja_online_pct": np.nan,
            "jual_online_pct": np.nan,
        },
        {
            "kode_wilayah": "3575",
            "tahun": 2020,
            "rt_akses_internet_pct": 86.41,
            "belanja_online_pct": 12.74,
            "jual_online_pct": 6.39,
        },
        {
            "kode_wilayah": "3575",
            "tahun": 2022,
            "rt_akses_internet_pct": 89.82,
            "belanja_online_pct": 17.46,
            "jual_online_pct": 5.04,
        },
        {
            "kode_wilayah": "3575",
            "tahun": 2023,
            "rt_akses_internet_pct": 93.44,
            "belanja_online_pct": 28.54,
            "jual_online_pct": 10.13,
        },
    ]
    df_net = pd.DataFrame(internet_records)

    # 5. Direct Traditional Market Traders & Facilities — Kota Pasuruan (2015-2025)
    # Harmonized Disperindag series in BPS Kota Pasuruan Dalam Angka 2016-2026 + ST1372/1632
    kota_pasar_records = [
        {
            "kode_wilayah": "3575",
            "tahun": 2015,
            "pedagang_ruko": np.nan,
            "pedagang_los": 849,
            "pedagang_kios": 592,
            "pedagang_nonkios": 1215,
            "pedagang_total": 2656,
            "sarana_ruko": 47,
            "sarana_los": np.nan,
            "sarana_kios": np.nan,
            "sarana_nonkios": np.nan,
            "sarana_total": np.nan,
            "sumber_pasar": "BPS 3575 ST1372",
        },
        {
            "kode_wilayah": "3575",
            "tahun": 2016,
            "pedagang_ruko": 36,
            "pedagang_los": 865,
            "pedagang_kios": 594,
            "pedagang_nonkios": 1227,
            "pedagang_total": 2725,
            "sarana_ruko": 47,
            "sarana_los": 1356,
            "sarana_kios": 708,
            "sarana_nonkios": np.nan,
            "sarana_total": np.nan,
            "sumber_pasar": "BPS 3575 ST1632 & KPDA 2018",
        },
        {
            "kode_wilayah": "3575",
            "tahun": 2017,
            "pedagang_ruko": 36,
            "pedagang_los": 1006,
            "pedagang_kios": 681,
            "pedagang_nonkios": 1314,
            "pedagang_total": 3037,
            "sarana_ruko": 47,
            "sarana_los": 1824,
            "sarana_kios": 827,
            "sarana_nonkios": 1898,
            "sarana_total": 4596,
            "sumber_pasar": "BPS KPDA 2021 (Tabel 11.1 & 11.3)",
        },
        {
            "kode_wilayah": "3575",
            "tahun": 2018,
            "pedagang_ruko": 36,
            "pedagang_los": 1077,
            "pedagang_kios": 667,
            "pedagang_nonkios": 1317,
            "pedagang_total": 3097,
            "sarana_ruko": 47,
            "sarana_los": 1817,
            "sarana_kios": 827,
            "sarana_nonkios": 1893,
            "sarana_total": 4584,
            "sumber_pasar": "BPS KPDA 2021-2022",
        },
        {
            "kode_wilayah": "3575",
            "tahun": 2019,
            "pedagang_ruko": 38,
            "pedagang_los": 1111,
            "pedagang_kios": 669,
            "pedagang_nonkios": 1268,
            "pedagang_total": 3086,
            "sarana_ruko": 47,
            "sarana_los": 1817,
            "sarana_kios": 827,
            "sarana_nonkios": 1888,
            "sarana_total": 4579,
            "sumber_pasar": "BPS KPDA 2021-2023",
        },
        {
            "kode_wilayah": "3575",
            "tahun": 2020,
            "pedagang_ruko": 40,
            "pedagang_los": 1147,
            "pedagang_kios": 686,
            "pedagang_nonkios": 1271,
            "pedagang_total": 3144,
            "sarana_ruko": 47,
            "sarana_los": 1799,
            "sarana_kios": 827,
            "sarana_nonkios": 1909,
            "sarana_total": 4582,
            "sumber_pasar": "BPS KPDA 2021-2024",
        },
        {
            "kode_wilayah": "3575",
            "tahun": 2021,
            "pedagang_ruko": 40,
            "pedagang_los": 947,
            "pedagang_kios": 1871,
            "pedagang_nonkios": np.nan,
            "pedagang_total": 2858,
            "sarana_ruko": 47,
            "sarana_los": 1411,
            "sarana_kios": 2518,
            "sarana_nonkios": np.nan,
            "sarana_total": 3976,
            "sumber_pasar": "BPS KPDA 2022-2025",
        },
        {
            "kode_wilayah": "3575",
            "tahun": 2022,
            "pedagang_ruko": 39,
            "pedagang_los": 884,
            "pedagang_kios": 672,
            "pedagang_nonkios": 1267,
            "pedagang_total": 2862,
            "sarana_ruko": 47,
            "sarana_los": 1339,
            "sarana_kios": 777,
            "sarana_nonkios": np.nan,
            "sarana_total": 2163,
            "sumber_pasar": "BPS KPDA 2023-2026 (sum R+L+K)",
        },
        {
            "kode_wilayah": "3575",
            "tahun": 2023,
            "pedagang_ruko": 34,
            "pedagang_los": 944,
            "pedagang_kios": 1945,
            "pedagang_nonkios": 166,
            "pedagang_total": 3089,
            "sarana_ruko": 47,
            "sarana_los": 1339,
            "sarana_kios": 2584,
            "sarana_nonkios": np.nan,
            "sarana_total": 3970,
            "sumber_pasar": "BPS KPDA 2024-2026",
        },
        {
            "kode_wilayah": "3575",
            "tahun": 2024,
            "pedagang_ruko": 30,
            "pedagang_los": 800,
            "pedagang_kios": 896,
            "pedagang_nonkios": 922,
            "pedagang_total": 2648,
            "sarana_ruko": 608,
            "sarana_los": 1298,
            "sarana_kios": 1585,
            "sarana_nonkios": np.nan,
            "sarana_total": 3491,
            "sumber_pasar": "BPS KPDA 2025-2026",
        },
        {
            "kode_wilayah": "3575",
            "tahun": 2025,
            "pedagang_ruko": 30,
            "pedagang_los": 784,
            "pedagang_kios": 914,
            "pedagang_nonkios": 975,
            "pedagang_total": 2703,
            "sarana_ruko": 608,
            "sarana_los": 1298,
            "sarana_kios": 1585,
            "sarana_nonkios": np.nan,
            "sarana_total": 3491,
            "sumber_pasar": "BPS KPDA 2026",
        },
    ]
    df_kota_pasar = pd.DataFrame(kota_pasar_records)
    df_kota_pasar.to_csv(PROC_DIR / "kota_pasuruan_pedagang_sarana_2015_2025.csv", index=False)

    # 6. Fiscal Proxy: Retribusi Daerah (Miliar Rp, pre-UU HKPD 2024 consistent basis 2014-2023)
    # Extracted from BPS Kabupaten/Kota Pasuruan Dalam Angka 2018-2024 Tabel 2.4.1 / 10.1.1
    retribusi_records = [
        # Kab Pasuruan (3514) - Miliar Rp
        {"kode_wilayah": "3514", "tahun": 2015, "retribusi_daerah_miliar": 46.807},
        {"kode_wilayah": "3514", "tahun": 2016, "retribusi_daerah_miliar": 46.003},
        {"kode_wilayah": "3514", "tahun": 2017, "retribusi_daerah_miliar": 41.354},
        {"kode_wilayah": "3514", "tahun": 2018, "retribusi_daerah_miliar": 40.328},
        {"kode_wilayah": "3514", "tahun": 2019, "retribusi_daerah_miliar": 51.894},
        {"kode_wilayah": "3514", "tahun": 2020, "retribusi_daerah_miliar": 34.237},
        {"kode_wilayah": "3514", "tahun": 2021, "retribusi_daerah_miliar": 30.095},
        {"kode_wilayah": "3514", "tahun": 2022, "retribusi_daerah_miliar": 33.795},
        {"kode_wilayah": "3514", "tahun": 2023, "retribusi_daerah_miliar": 39.396},
        # Kota Pasuruan (3575) - Miliar Rp (2014-2021 verified from BPS Dalam Angka)
        {"kode_wilayah": "3575", "tahun": 2014, "retribusi_daerah_miliar": 9.524},
        {"kode_wilayah": "3575", "tahun": 2015, "retribusi_daerah_miliar": 7.802},
        {"kode_wilayah": "3575", "tahun": 2016, "retribusi_daerah_miliar": 7.909},
        {"kode_wilayah": "3575", "tahun": 2017, "retribusi_daerah_miliar": 8.114},
        {"kode_wilayah": "3575", "tahun": 2018, "retribusi_daerah_miliar": 8.230},
        {"kode_wilayah": "3575", "tahun": 2019, "retribusi_daerah_miliar": 8.114},
        {"kode_wilayah": "3575", "tahun": 2020, "retribusi_daerah_miliar": 7.195},
        {"kode_wilayah": "3575", "tahun": 2021, "retribusi_daerah_miliar": 7.591},
        {"kode_wilayah": "3575", "tahun": 2022, "retribusi_daerah_miliar": 8.117},
        {"kode_wilayah": "3575", "tahun": 2023, "retribusi_daerah_miliar": 11.353},
    ]
    df_ret = pd.DataFrame(retribusi_records)

    # 7. PODES Traditional Markets vs Modern Minimarkets (2014, 2018, 2020, 2021, 2024, 2025)
    podes_records = [
        # Kab Pasuruan (3514) - 365 desa/kelurahan
        {
            "kode_wilayah": "3514",
            "wilayah": "Kabupaten Pasuruan",
            "tahun": 2018,
            "desa_pasar_permanen": 61,
            "desa_pasar_semiperm": np.nan,
            "desa_pasar_tanpa_bgn": 24,
            "desa_pertokoan": 54,
            "desa_minimarket": 113,
            "unit_pasar_permanen": np.nan,
            "unit_pasar_semiperm": np.nan,
            "unit_pasar_tanpa_bgn": np.nan,
            "unit_pasar_total": np.nan,
            "unit_pertokoan": np.nan,
            "unit_minimarket": np.nan,
            "sumber": "BPS PODES 2018 (3500:ST1757 & VAR532; permanen+semi=61)",
        },
        {
            "kode_wilayah": "3514",
            "wilayah": "Kabupaten Pasuruan",
            "tahun": 2021,
            "desa_pasar_permanen": 58,
            "desa_pasar_semiperm": 29,
            "desa_pasar_tanpa_bgn": 20,
            "desa_pertokoan": 78,
            "desa_minimarket": 123,
            "unit_pasar_permanen": np.nan,
            "unit_pasar_semiperm": np.nan,
            "unit_pasar_tanpa_bgn": np.nan,
            "unit_pasar_total": np.nan,
            "unit_pertokoan": np.nan,
            "unit_minimarket": np.nan,
            "sumber": "BPS PODES Jatim 2021 (Tabel 21.1 & 21.2)",
        },
        {
            "kode_wilayah": "3514",
            "wilayah": "Kabupaten Pasuruan",
            "tahun": 2024,
            "desa_pasar_permanen": 71,
            "desa_pasar_semiperm": 27,
            "desa_pasar_tanpa_bgn": 20,
            "desa_pertokoan": 64,
            "desa_minimarket": 144,
            "unit_pasar_permanen": 74,
            "unit_pasar_semiperm": 30,
            "unit_pasar_tanpa_bgn": 25,
            "unit_pasar_total": 129,
            "unit_pertokoan": 112,
            "unit_minimarket": 314,
            "sumber": "BPS PODES Kab. Pasuruan & Jatim 2024",
        },
        {
            "kode_wilayah": "3514",
            "wilayah": "Kabupaten Pasuruan",
            "tahun": 2025,
            "desa_pasar_permanen": 77,
            "desa_pasar_semiperm": 26,
            "desa_pasar_tanpa_bgn": 22,
            "desa_pertokoan": 74,
            "desa_minimarket": 148,
            "unit_pasar_permanen": 81,
            "unit_pasar_semiperm": 29,
            "unit_pasar_tanpa_bgn": 28,
            "unit_pasar_total": 138,
            "unit_pertokoan": 130,
            "unit_minimarket": 334,
            "sumber": "BPS PODES Kab. Pasuruan & Jatim 2025",
        },
        # Kota Pasuruan (3575) - 34 kelurahan
        {
            "kode_wilayah": "3575",
            "wilayah": "Kota Pasuruan",
            "tahun": 2014,
            "desa_pasar_permanen": np.nan,
            "desa_pasar_semiperm": np.nan,
            "desa_pasar_tanpa_bgn": np.nan,
            "desa_pertokoan": np.nan,
            "desa_minimarket": np.nan,
            "unit_pasar_permanen": 4,
            "unit_pasar_semiperm": 4,
            "unit_pasar_tanpa_bgn": 5,
            "unit_pasar_total": 13,
            "unit_pertokoan": np.nan,
            "unit_minimarket": 57,
            "sumber": "BPS Kota Pasuruan ST1152 & ST1153 (PODES 2014)",
        },
        {
            "kode_wilayah": "3575",
            "wilayah": "Kota Pasuruan",
            "tahun": 2018,
            "desa_pasar_permanen": 6,
            "desa_pasar_semiperm": np.nan,
            "desa_pasar_tanpa_bgn": 7,
            "desa_pertokoan": 13,
            "desa_minimarket": 23,
            "unit_pasar_permanen": np.nan,
            "unit_pasar_semiperm": np.nan,
            "unit_pasar_tanpa_bgn": np.nan,
            "unit_pasar_total": np.nan,
            "unit_pertokoan": np.nan,
            "unit_minimarket": np.nan,
            "sumber": "BPS PODES 2018 (3500:ST1757 & VAR532)",
        },
        {
            "kode_wilayah": "3575",
            "wilayah": "Kota Pasuruan",
            "tahun": 2020,
            "desa_pasar_permanen": np.nan,
            "desa_pasar_semiperm": np.nan,
            "desa_pasar_tanpa_bgn": np.nan,
            "desa_pertokoan": np.nan,
            "desa_minimarket": np.nan,
            "unit_pasar_permanen": np.nan,
            "unit_pasar_semiperm": np.nan,
            "unit_pasar_tanpa_bgn": np.nan,
            "unit_pasar_total": 12,
            "unit_pertokoan": 29,
            "unit_minimarket": 69,
            "sumber": "BPS Laporan Eksekutif PODES Kota Pasuruan 2020 (Tabel 6.1)",
        },
        {
            "kode_wilayah": "3575",
            "wilayah": "Kota Pasuruan",
            "tahun": 2021,
            "desa_pasar_permanen": 6,
            "desa_pasar_semiperm": 2,
            "desa_pasar_tanpa_bgn": 3,
            "desa_pertokoan": 16,
            "desa_minimarket": 21,
            "unit_pasar_permanen": np.nan,
            "unit_pasar_semiperm": np.nan,
            "unit_pasar_tanpa_bgn": np.nan,
            "unit_pasar_total": np.nan,
            "unit_pertokoan": np.nan,
            "unit_minimarket": np.nan,
            "sumber": "BPS PODES Jatim 2021 (Tabel 21.1 & 21.2)",
        },
        {
            "kode_wilayah": "3575",
            "wilayah": "Kota Pasuruan",
            "tahun": 2024,
            "desa_pasar_permanen": 6,
            "desa_pasar_semiperm": 1,
            "desa_pasar_tanpa_bgn": 4,
            "desa_pertokoan": 17,
            "desa_minimarket": 26,
            "unit_pasar_permanen": 7,
            "unit_pasar_semiperm": 1,
            "unit_pasar_tanpa_bgn": 4,
            "unit_pasar_total": 12,
            "unit_pertokoan": 27,
            "unit_minimarket": 70,
            "sumber": "BPS PODES Kota Pasuruan & Jatim 2024",
        },
        {
            "kode_wilayah": "3575",
            "wilayah": "Kota Pasuruan",
            "tahun": 2025,
            "desa_pasar_permanen": 6,
            "desa_pasar_semiperm": 1,
            "desa_pasar_tanpa_bgn": 4,
            "desa_pertokoan": 18,
            "desa_minimarket": 27,
            "unit_pasar_permanen": 7,
            "unit_pasar_semiperm": 1,
            "unit_pasar_tanpa_bgn": 4,
            "unit_pasar_total": 12,
            "unit_pertokoan": 28,
            "unit_minimarket": 78,
            "sumber": "BPS PODES Kota Pasuruan & Jatim 2025",
        },
    ]
    df_podes = pd.DataFrame(podes_records)
    df_podes.to_csv(PROC_DIR / "podes_pasar_vs_modern_pasuruan.csv", index=False)

    # Merge everything onto annual grid
    panel = grid.copy()
    for part, cols in [
        (pdrb_g_all, ["kode_wilayah", "tahun"]),
        (pdrb_tot_all, ["kode_wilayah", "tahun"]),
        (konsumsi_all, ["kode_wilayah", "tahun"]),
        (
            pdrb_kap[["kode_wilayah", "tahun", "pdrb_perkapita_adhb_ribu"]],
            ["kode_wilayah", "tahun"],
        ),
        (
            growth_ek[["kode_wilayah", "tahun", "pertumbuhan_ekonomi_pct"]],
            ["kode_wilayah", "tahun"],
        ),
        (tpt[["kode_wilayah", "tahun", "tpt_pct"]], ["kode_wilayah", "tahun"]),
        (miskin[["kode_wilayah", "tahun", "kemiskinan_pct"]], ["kode_wilayah", "tahun"]),
        (penduduk, ["kode_wilayah", "tahun"]),
        (df_net, ["kode_wilayah", "tahun"]),
        (df_kota_pasar.drop(columns=["sumber_pasar"]), ["kode_wilayah", "tahun"]),
        (df_ret, ["kode_wilayah", "tahun"]),
        (
            df_podes[
                ["kode_wilayah", "tahun", "desa_minimarket", "unit_pasar_total", "unit_minimarket"]
            ],
            ["kode_wilayah", "tahun"],
        ),
    ]:
        panel = panel.merge(part, on=cols, how="left")

    # Derived analytical metrics
    panel = panel.sort_values(["kode_wilayah", "tahun"]).reset_index(drop=True)
    panel["pangsa_pdrb_g_pct"] = (
        panel["pdrb_g_adhk_miliar"] / panel["pdrb_total_adhk_miliar"]
    ) * 100.0
    panel["pdrb_g_yoy_pct"] = (
        panel.groupby("kode_wilayah")["pdrb_g_adhk_miliar"].pct_change(fill_method=None) * 100.0
    )
    panel["konsumsi_rt_yoy_pct"] = (
        panel.groupby("kode_wilayah")["konsumsi_rt_adhk_miliar"].pct_change(fill_method=None)
        * 100.0
    )
    panel["retribusi_yoy_pct"] = (
        panel.groupby("kode_wilayah")["retribusi_daerah_miliar"].pct_change(fill_method=None)
        * 100.0
    )
    assert len(panel) == 26, f"Expected 26 rows (2 regions x 13 years), got {len(panel)}"

    # Save annual panel
    panel.to_csv(PROC_DIR / "panel_pasuruan_tahunan.csv", index=False)
    panel.to_parquet(PROC_DIR / "panel_pasuruan_tahunan.parquet", index=False)
    return panel


def build_high_freq_datasets() -> None:
    # 1. Quarterly PDRB 2022-2026 (Kab & Kota Pasuruan from 3500:626 + 3514:146,178 + 3575:432,452)
    q_prov = load_dyn("3500_var626_jatim_pdrb_triwulan_adhk_kabkota.csv")
    q_prov = q_prov[q_prov["vervar_label"].str.contains("Pasuruan", case=False, na=False)].copy()
    q_prov = q_prov[q_prov["turtahun_label"].str.contains("Triwulan", case=False, na=False)].copy()
    q_map = {"Triwulan I": 1, "Triwulan II": 2, "Triwulan III": 3, "Triwulan IV": 4}
    q_prov["q"] = q_prov["turtahun_label"].map(q_map)
    q_prov = q_prov.dropna(subset=["q", "tahun", "value_num"])
    q_prov["kode_wilayah"] = np.where(
        q_prov["vervar_label"].str.contains("Kota", case=False), "3575", "3514"
    )
    q_prov["wilayah"] = np.where(
        q_prov["kode_wilayah"] == "3575", "Kota Pasuruan", "Kabupaten Pasuruan"
    )
    q_prov["ds"] = pd.to_datetime(
        q_prov["tahun"].astype(int).astype(str)
        + "-"
        + (q_prov["q"].astype(int) * 3).astype(str).str.zfill(2)
        + "-01"
    )
    q_out = q_prov[["kode_wilayah", "wilayah", "tahun", "q", "ds", "value_num"]].rename(
        columns={"value_num": "pdrb_total_adhk_triwulan_miliar"}
    )
    q_out = q_out.sort_values(["kode_wilayah", "ds"]).reset_index(drop=True)
    q_out.to_csv(PROC_DIR / "pasuruan_pdrb_triwulan_2022_2026.csv", index=False)

    # 2. Monthly Inflation YoY Provinsi Jawa Timur (2013-2026, 166 monthly observations!)
    inf = load_dyn("3500_var46_jatim_inflasi_yoy_bulanan.csv")
    month_map = {
        "Januari": 1,
        "Februari": 2,
        "Maret": 3,
        "April": 4,
        "Mei": 5,
        "Juni": 6,
        "Juli": 7,
        "Agustus": 8,
        "September": 9,
        "Oktober": 10,
        "November": 11,
        "Desember": 12,
    }
    inf["bulan"] = inf["vervar_label"].astype(str).str.strip().map(month_map)
    inf = inf.dropna(subset=["bulan", "tahun", "value_num"]).copy()
    inf["ds"] = pd.to_datetime(
        inf["tahun"].astype(int).astype(str)
        + "-"
        + inf["bulan"].astype(int).astype(str).str.zfill(2)
        + "-01"
    )
    inf_out = inf[["ds", "tahun", "bulan", "vervar_label", "value_num"]].rename(
        columns={"value_num": "inflasi_yoy_pct"}
    )
    inf_out = inf_out.sort_values("ds").reset_index(drop=True)
    inf_out.to_csv(PROC_DIR / "jatim_inflasi_bulanan_2013_2026.csv", index=False)

    # 3. District-level PODES 2025 spatial hotspots (24 kec Kab Pasuruan + 4 kec Kota Pasuruan)
    kec_rows = [
        # Kabupaten Pasuruan (PODES 2025 Tabel 11.1 & 11.2)
        ("3514", "Kabupaten Pasuruan", "Purwodadi", 0, 3, 2, 0, 5),
        ("3514", "Kabupaten Pasuruan", "Tutur", 9, 3, 1, 1, 14),
        ("3514", "Kabupaten Pasuruan", "Puspo", 3, 4, 0, 0, 1),
        ("3514", "Kabupaten Pasuruan", "Tosari", 2, 1, 2, 0, 1),
        ("3514", "Kabupaten Pasuruan", "Lumbang", 1, 0, 0, 0, 2),
        ("3514", "Kabupaten Pasuruan", "Pasrepan", 1, 2, 2, 1, 12),
        ("3514", "Kabupaten Pasuruan", "Kejayan", 3, 1, 2, 1, 7),
        ("3514", "Kabupaten Pasuruan", "Wonorejo", 2, 1, 0, 0, 11),
        ("3514", "Kabupaten Pasuruan", "Purwosari", 8, 2, 0, 0, 21),
        ("3514", "Kabupaten Pasuruan", "Prigen", 1, 3, 0, 1, 15),
        ("3514", "Kabupaten Pasuruan", "Sukorejo", 7, 2, 1, 0, 21),
        ("3514", "Kabupaten Pasuruan", "Pandaan", 25, 5, 3, 1, 48),
        ("3514", "Kabupaten Pasuruan", "Gempol", 10, 8, 4, 9, 25),
        ("3514", "Kabupaten Pasuruan", "Beji", 3, 7, 0, 1, 23),
        ("3514", "Kabupaten Pasuruan", "Bangil", 18, 3, 3, 5, 32),
        ("3514", "Kabupaten Pasuruan", "Rembang", 0, 6, 0, 0, 14),
        ("3514", "Kabupaten Pasuruan", "Kraton", 7, 7, 4, 0, 18),
        ("3514", "Kabupaten Pasuruan", "Pohjentrek", 3, 4, 1, 0, 4),
        ("3514", "Kabupaten Pasuruan", "Gondangwetan", 5, 3, 0, 0, 13),
        ("3514", "Kabupaten Pasuruan", "Rejoso", 3, 4, 0, 2, 6),
        ("3514", "Kabupaten Pasuruan", "Winongan", 4, 3, 0, 0, 8),
        ("3514", "Kabupaten Pasuruan", "Grati", 7, 3, 2, 5, 15),
        ("3514", "Kabupaten Pasuruan", "Lekok", 1, 3, 1, 0, 8),
        ("3514", "Kabupaten Pasuruan", "Nguling", 7, 3, 1, 1, 10),
        # Kota Pasuruan (PODES 2025 Tabel 10.1 & 10.2)
        ("3575", "Kota Pasuruan", "Gadingrejo", 5, 3, 0, 1, 12),
        ("3575", "Kota Pasuruan", "Purworejo", 9, 1, 0, 1, 31),
        ("3575", "Kota Pasuruan", "Bugulkidul", 0, 0, 0, 0, 7),
        ("3575", "Kota Pasuruan", "Panggungrejo", 14, 3, 1, 2, 28),
    ]
    df_kec = pd.DataFrame(
        kec_rows,
        columns=[
            "kode_wilayah",
            "wilayah",
            "kecamatan",
            "kelompok_pertokoan",
            "pasar_permanen",
            "pasar_semipermanen",
            "pasar_tanpa_bangunan",
            "minimarket_swalayan",
        ],
    )
    df_kec["pasar_total"] = (
        df_kec["pasar_permanen"] + df_kec["pasar_semipermanen"] + df_kec["pasar_tanpa_bangunan"]
    )
    df_kec["rasio_minimarket_per_pasar"] = df_kec["minimarket_swalayan"] / df_kec[
        "pasar_total"
    ].replace(0, np.nan)
    df_kec.to_csv(PROC_DIR / "podes_kecamatan_pasuruan_2025.csv", index=False)


if __name__ == "__main__":
    panel = build_annual_panel()
    build_high_freq_datasets()
    print("=== MASTER PANEL BUILT SUCCESSFULLY ===")
    print(
        panel[
            [
                "kode_wilayah",
                "tahun",
                "pdrb_g_adhk_miliar",
                "pdrb_g_yoy_pct",
                "konsumsi_rt_adhk_miliar",
                "pedagang_total",
                "pedagang_los",
                "retribusi_daerah_miliar",
                "rt_akses_internet_pct",
                "belanja_online_pct",
                "kemiskinan_pct",
                "tpt_pct",
            ]
        ].to_string(index=False)
    )
