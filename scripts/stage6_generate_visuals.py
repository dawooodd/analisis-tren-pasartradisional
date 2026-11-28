"""Stage 6: Generate 4 plain-language analytical figures (300 DPI) + 1 easy-to-read
editorial infographic poster (PNG) from verified BPS WebAPI data and Facebook Prophet outputs.

All labels, titles, and callouts are written in plain, everyday Indonesian so general
audiences (traders, citizens, policymakers) can immediately grasp every insight.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.gridspec as gridspec
import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
PRES = PROC / "prophet_results"
FIG_DIR = ROOT / "reports" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

PAL = {
    "navy": "#0F172A",
    "slate": "#334155",
    "muted": "#64748B",
    "grid": "#E2E8F0",
    "bg": "#F8FAFC",
    "white": "#FFFFFF",
    "blue": "#1D4ED8",
    "sky": "#0284C7",
    "teal": "#0D9488",
    "amber": "#D97706",
    "orange": "#EA580C",
    "red": "#DC2626",
    "rose_light": "#FEE2E2",
    "amber_light": "#FEF3C7",
    "blue_light": "#DBEAFE",
    "teal_light": "#CCFBF1",
    "purple": "#7C3AED",
}

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.9,
        "axes.facecolor": PAL["white"],
        "figure.facecolor": PAL["white"],
        "xtick.color": PAL["slate"],
        "ytick.color": PAL["slate"],
        "text.color": PAL["navy"],
    }
)


def load_all_inputs() -> dict:
    return {
        "panel": pd.read_csv(PROC / "panel_pasuruan_modeling.csv", dtype={"kode_wilayah": str}),
        "podes": pd.read_csv(
            PROC / "podes_pasar_vs_modern_pasuruan.csv", dtype={"kode_wilayah": str}
        ),
        "kota_pasar": pd.read_csv(
            PROC / "kota_pasuruan_pedagang_sarana_2015_2025.csv", dtype={"kode_wilayah": str}
        ),
        "kec": pd.read_csv(
            PRES / "kecamatan_pressure_ranking_2025.csv", dtype={"kode_wilayah": str}
        ),
        "cf_3514": pd.read_csv(PRES / "prophet_pdrb_g_counterfactual_3514.csv"),
        "cf_3575": pd.read_csv(PRES / "prophet_pdrb_g_counterfactual_3575.csv"),
        "cl_3514": pd.read_csv(PRES / "prophet_clean_pdrb_g_3514.csv"),
        "cl_3575": pd.read_csv(PRES / "prophet_clean_pdrb_g_3575.csv"),
        "cf_tot": pd.read_csv(PRES / "prophet_kota_total_pedagang_counterfactual.csv"),
        "cf_los": pd.read_csv(PRES / "prophet_kota_pedagang_los_counterfactual.csv"),
        "cl_tot": pd.read_csv(PRES / "prophet_clean_kota_pedagang_total.csv"),
        "cl_los": pd.read_csv(PRES / "prophet_clean_kota_pedagang_los.csv"),
        "ret_3514": pd.read_csv(PRES / "prophet_retribusi_counterfactual_3514.csv"),
        "ret_3575": pd.read_csv(PRES / "prophet_retribusi_counterfactual_3575.csv"),
        "inf_fc": pd.read_csv(PRES / "prophet_inflasi_bulanan_jatim.csv", parse_dates=["ds"]),
        "summary": json.loads((PRES / "prophet_analysis_summary.json").read_text(encoding="utf-8")),
        "attr": json.loads((PRES / "driver_attribution.json").read_text(encoding="utf-8")),
    }


def style_ax(ax: plt.Axes) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color=PAL["grid"], linestyle="--", linewidth=0.7, alpha=0.8)
    ax.set_axisbelow(True)


# =============================================================================
# FIGURE 1: Perputaran Ekonomi Perdagangan — Dampak Puncak COVID-19
# =============================================================================
def make_fig1(d: dict) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(16, 6.8), dpi=300)
    fig.patch.set_facecolor(PAL["white"])

    configs = [
        (
            axes[0],
            "3514",
            "Kabupaten Pasuruan",
            d["cf_3514"],
            d["cl_3514"],
            d["summary"]["model1_pdrb_perdagangan"]["3514"],
            1000.0,
            "Nilai Perputaran Dagang (Triliun Rp)",
            PAL["blue"],
        ),
        (
            axes[1],
            "3575",
            "Kota Pasuruan",
            d["cf_3575"],
            d["cl_3575"],
            d["summary"]["model1_pdrb_perdagangan"]["3575"],
            1.0,
            "Nilai Perputaran Dagang (Miliar Rp)",
            PAL["teal"],
        ),
    ]

    for ax, kode, title, cf, cl, meta, div, ylabel, col_main in configs:
        style_ax(ax)
        ax.axvspan(
            2019.65,
            2021.35,
            color=PAL["rose_light"],
            alpha=0.65,
            zorder=0,
            label="Masa Puncak COVID-19 (PSBB & PPKM)",
        )

        cf_sub = cf[(cf["tahun"] >= 2019) & (cf["tahun"] <= 2025)]
        ax.plot(
            cf_sub["tahun"],
            cf_sub["cf_yhat"] / div,
            linestyle="--",
            color=PAL["muted"],
            linewidth=2.1,
            label="Perkiraan Normal (Jika Tanpa COVID-19)",
            zorder=2,
        )

        loss_sub = cf[(cf["tahun"] >= 2019) & (cf["tahun"] <= 2025)].dropna(subset=["actual"])
        ax.fill_between(
            loss_sub["tahun"],
            loss_sub["actual"] / div,
            loss_sub["cf_yhat"] / div,
            where=(loss_sub["cf_yhat"] > loss_sub["actual"]),
            color=PAL["red"],
            alpha=0.14,
            interpolate=True,
            label="Selisih Kerugian Akibat Pandemi",
        )

        fc_sub = cl[cl["tahun"] >= 2025]
        ax.fill_between(
            fc_sub["tahun"],
            fc_sub["yhat_lower"] / div,
            fc_sub["yhat_upper"] / div,
            color=col_main,
            alpha=0.16,
            label="Rentang Perkiraan 2026–2029",
        )
        ax.plot(
            fc_sub["tahun"],
            fc_sub["yhat"] / div,
            linestyle=":",
            color=col_main,
            linewidth=2.4,
            marker="D",
            markersize=5,
            label="Ramalan Facebook Prophet (2026–2029)",
            zorder=4,
        )

        act = cf.dropna(subset=["actual"])
        ax.plot(
            act["tahun"],
            act["actual"] / div,
            color=col_main,
            linewidth=2.8,
            marker="o",
            markersize=6.5,
            markerfacecolor=PAL["white"],
            markeredgewidth=2.2,
            label="Kenyataan Data Resmi BPS (2013–2025)",
            zorder=5,
        )

        p20 = act[act["tahun"] == 2020].iloc[0]
        ax.scatter(
            [2020],
            [p20["actual"] / div],
            color=PAL["red"],
            s=110,
            zorder=6,
            edgecolor=PAL["white"],
            linewidth=1.8,
        )

        gap20_txt = (
            f"Jatuh saat COVID-19 (2020)\n"
            f"Turun {abs(meta['yoy_shock_2020_pct']):.1f}% dari 2019\n"
            f"Tertinggal {abs(meta['gap_vs_cf_2020_pct']):.1f}% dari normal"
        )
        y_off = -1.35 if kode == "3514" else -265
        ax.annotate(
            gap20_txt,
            xy=(2020, p20["actual"] / div),
            xytext=(2015.8, p20["actual"] / div + y_off),
            fontsize=8.6,
            fontweight="bold",
            color=PAL["red"],
            bbox=dict(boxstyle="round,pad=0.4", fc="#FFF5F5", ec=PAL["red"], lw=1.1),
            arrowprops=dict(
                arrowstyle="->", color=PAL["red"], lw=1.4, connectionstyle="arc3,rad=0.15"
            ),
            zorder=7,
        )

        p25 = cf[cf["tahun"] == 2025].iloc[0]
        pulih_pct = int(round(meta["recovery_rate_2025"] * 100))
        ax.annotate(
            f"Hingga 2025 Belum Pulih Penuh:\n"
            f"Masih tertinggal {abs(meta['scarring_gap_2025_pct']):.1f}%\n"
            f"(Baru pulih ~{pulih_pct}%)",
            xy=(2025, (p25["actual"] + p25["cf_yhat"]) / (2 * div)),
            xytext=(2021.8, p25["cf_yhat"] / div + (0.45 if kode == "3514" else 135)),
            fontsize=8.4,
            fontweight="bold",
            color=PAL["navy"],
            bbox=dict(boxstyle="round,pad=0.35", fc=PAL["amber_light"], ec=PAL["amber"], lw=1.0),
            arrowprops=dict(arrowstyle="->", color=PAL["amber"], lw=1.3),
            zorder=7,
        )

        cum_str = f"Rp {abs(meta['cumulative_loss_2020_2025_miliar']) / 1000:.2f} Triliun"
        cl_ev = d["attr"]["clean_prophet_event_models"][f"pdrb_g_{kode}"]
        ak_pct = 100.0 - cl_ev["mape_pct"]
        covid_eff = cl_ev["covid_holiday_peak_effect"] / div
        kpi_box = (
            f"Total Kerugian 2020–2025: {cum_str}\n"
            f"Pukulan Langsung COVID 2020: {covid_eff:+.2f} {'T' if div == 1000 else 'M'}\n"
            f"Tingkat Akurasi Ramalan Prophet: {ak_pct:.1f}%"
        )
        ax.text(
            0.025,
            0.96,
            kpi_box,
            transform=ax.transAxes,
            va="top",
            ha="left",
            fontsize=8.3,
            color=PAL["navy"],
            bbox=dict(boxstyle="round,pad=0.45", fc=PAL["bg"], ec="#CBD5E1", lw=1.0),
        )

        ax.set_title(title, fontsize=12.8, fontweight="bold", pad=12, color=PAL["navy"])
        ax.set_ylabel(ylabel, fontsize=10, fontweight="bold")
        ax.set_xlabel("Tahun", fontsize=10, fontweight="bold")
        ax.set_xticks(range(2013, 2030, 2))
        ax.set_xlim(2012.5, 2029.6)
        ax.legend(
            loc="lower right",
            fontsize=7.8,
            frameon=True,
            facecolor=PAL["white"],
            edgecolor="#E2E8F0",
        )

    fig.suptitle(
        "Seberapa Besar Pukulan Puncak COVID-19 ke Perputaran Ekonomi Perdagangan Pasuruan?",
        fontsize=14.2,
        fontweight="bold",
        y=0.98,
    )
    fig.text(
        0.5,
        0.925,
        "Perbandingan Kenyataan (Garis Penuh) vs Perkiraan Jika Tidak Ada COVID-19 "
        "(Garis Putus-Putus) | Data Resmi BPS (2013–2025)",
        ha="center",
        fontsize=9.8,
        color=PAL["muted"],
    )
    plt.tight_layout(rect=[0, 0.02, 1, 0.90])
    fig.savefig(FIG_DIR / "fig1_prophet_pdrb_covid_shock.png", dpi=300)
    plt.close(fig)


# =============================================================================
# FIGURE 2: Jumlah Pedagang & Lapak Los di Pasar Tradisional Kota Pasuruan
# =============================================================================
def make_fig2(d: dict) -> None:
    fig = plt.figure(figsize=(16, 7.2), dpi=300)
    gs = gridspec.GridSpec(1, 3, width_ratios=[1.25, 1.25, 0.95], wspace=0.25)

    panels = [
        (
            fig.add_subplot(gs[0, 0]),
            "A. Total Semua Pedagang Pasar Kota Pasuruan",
            d["cf_tot"],
            d["cl_tot"],
            d["summary"]["model2_kota_pedagang_pasar"]["total_pedagang"],
            d["attr"]["clean_prophet_event_models"]["kota_pedagang_total"],
            PAL["blue"],
            "Jumlah Pedagang (Orang)",
        ),
        (
            fig.add_subplot(gs[0, 1]),
            "B. Pedagang Los (Penjual Bahan Harian)",
            d["cf_los"],
            d["cl_los"],
            d["summary"]["model2_kota_pedagang_pasar"]["pedagang_los"],
            d["attr"]["clean_prophet_event_models"]["kota_pedagang_los"],
            PAL["orange"],
            "Jumlah Pedagang Los (Orang)",
        ),
    ]

    for ax, title, cf, cl, meta, cl_meta, col_main, ylabel in panels:
        style_ax(ax)
        ax.axvspan(
            2020.4,
            2022.3,
            color=PAL["rose_light"],
            alpha=0.65,
            label="Masa PPKM Darurat (2021–2022)",
        )

        cf_sub = cf[(cf["tahun"] >= 2019) & (cf["tahun"] <= 2025)]
        ax.plot(
            cf_sub["tahun"],
            cf_sub["cf_yhat"],
            "--",
            color=PAL["muted"],
            lw=2.0,
            label="Perkiraan Normal (Tanpa COVID-19)",
        )

        loss = cf[(cf["tahun"] >= 2020) & (cf["tahun"] <= 2025)].dropna(subset=["actual"])
        ax.fill_between(
            loss["tahun"],
            loss["actual"],
            loss["cf_yhat"],
            color=PAL["red"],
            alpha=0.14,
            label="Pedagang yang Hilang dari Tren Normal",
        )

        fc = cl[cl["tahun"] >= 2025]
        ax.fill_between(
            fc["tahun"],
            fc["yhat_lower"],
            fc["yhat_upper"],
            color=col_main,
            alpha=0.16,
            label="Rentang Ramalan 2026–2029",
        )
        ax.plot(
            fc["tahun"],
            fc["yhat"],
            ":",
            color=col_main,
            lw=2.3,
            marker="D",
            markersize=5,
            label="Ramalan Jika Dibiarkan (2026–2029)",
        )

        act = cf.dropna(subset=["actual"])
        ax.plot(
            act["tahun"],
            act["actual"],
            color=col_main,
            lw=2.8,
            marker="o",
            markersize=6.5,
            markerfacecolor=PAL["white"],
            markeredgewidth=2.2,
            label="Kenyataan Data BPS (2015–2025)",
        )

        v20 = meta["actual_2020_peak"]
        v21 = meta["actual_2021_ppkm"]
        v25 = meta["actual_2025"]
        v29 = cl_meta["forecast_2029"]
        ax.scatter([2021], [v21], color=PAL["red"], s=110, zorder=6, edgecolor=PAL["white"], lw=1.6)
        ax.annotate(
            f"Puncak 2020:\n{v20:,.0f} org".replace(",", "."),
            xy=(2020, v20),
            xytext=(2016.6, v20 + (220 if "Total" in title else 120)),
            fontsize=8.2,
            fontweight="bold",
            arrowprops=dict(arrowstyle="->", color=PAL["slate"], lw=1.1),
        )
        ax.annotate(
            f"Anjlok PPKM 2021:\n{v21:,.0f} org ({meta['drop_2020_2021_pct']:.1f}%)".replace(
                ",", "."
            ),
            xy=(2021, v21),
            xytext=(2015.2, v21 - (420 if "Total" in title else 240)),
            fontsize=8.1,
            fontweight="bold",
            color=PAL["red"],
            bbox=dict(boxstyle="round,pad=0.32", fc="#FFF5F5", ec=PAL["red"], lw=1.0),
            arrowprops=dict(arrowstyle="->", color=PAL["red"], lw=1.2),
        )
        ax.annotate(
            f"2025: {v25:,.0f} org\n({meta['gap_vs_cf_2025_pct']:.0f}% dari normal)".replace(
                ",", "."
            ),
            xy=(2025, v25),
            xytext=(2022.1, v25 - (460 if "Total" in title else 215)),
            fontsize=8.1,
            fontweight="bold",
            color=PAL["navy"],
            bbox=dict(boxstyle="round,pad=0.3", fc=PAL["amber_light"], ec=PAL["amber"], lw=0.9),
            arrowprops=dict(arrowstyle="->", color=PAL["amber"], lw=1.1),
        )
        ax.annotate(
            f"Jika Dibiarkan\n2029: ~{v29:,.0f}".replace(",", "."),
            xy=(2029, v29),
            xytext=(2025.8, v29 + (290 if "Total" in title else 200)),
            fontsize=8.1,
            fontweight="bold",
            color=col_main,
            bbox=dict(boxstyle="round,pad=0.3", fc=PAL["bg"], ec=col_main, lw=1.0),
            arrowprops=dict(arrowstyle="->", color=col_main, lw=1.1),
        )

        ak_pct = 100.0 - cl_meta["mape_pct"]
        ax.text(
            0.03,
            0.96,
            f"Dampak Langsung COVID: {cl_meta['covid_holiday_peak_effect']:+.0f} pedagang\n"
            f"Akurasi Model Prophet: {ak_pct:.1f}%",
            transform=ax.transAxes,
            va="top",
            fontsize=8.0,
            bbox=dict(boxstyle="round,pad=0.38", fc=PAL["bg"], ec="#CBD5E1"),
        )
        ax.set_title(title, fontsize=11.3, fontweight="bold", pad=10)
        ax.set_ylabel(ylabel, fontsize=9.5, fontweight="bold")
        ax.set_xlabel("Tahun", fontsize=9.5, fontweight="bold")
        ax.set_xticks(range(2015, 2030, 2))
        ax.set_xlim(2014.5, 2029.6)
        ax.legend(loc="lower left", fontsize=7.2, frameon=True, facecolor=PAL["white"])

    # Panel C: Penyusutan Lapak Los Fisik
    ax3 = fig.add_subplot(gs[0, 2])
    style_ax(ax3)
    kp = d["kota_pasar"].dropna(subset=["sarana_los"]).copy()
    kp = kp[kp["tahun"] >= 2017]
    colors_bar = [
        PAL["teal"] if y <= 2020 else (PAL["red"] if y == 2021 else PAL["amber"])
        for y in kp["tahun"]
    ]
    bars = ax3.bar(
        kp["tahun"].astype(str),
        kp["sarana_los"],
        color=colors_bar,
        width=0.58,
        edgecolor=PAL["white"],
        lw=1.0,
    )
    for b, val in zip(bars, kp["sarana_los"], strict=False):
        ax3.text(
            b.get_x() + b.get_width() / 2,
            val + 26,
            f"{val:,.0f}".replace(",", "."),
            ha="center",
            va="bottom",
            fontsize=7.1,
            fontweight="bold",
        )
    ax3.annotate(
        "Hilang 388 lapak\nsaat PPKM 2021\n(-21,6%!)",
        xy=(4.05, 1500),
        xytext=(4.35, 1765),
        fontsize=8.0,
        fontweight="bold",
        color=PAL["red"],
        bbox=dict(boxstyle="round,pad=0.32", fc="#FFF5F5", ec=PAL["red"]),
        arrowprops=dict(arrowstyle="->", color=PAL["red"], lw=1.2),
    )
    ax3.set_title(
        "C. Lapak Los Aktif Menyusut\n-28,8% sejak 2017", fontsize=10.8, fontweight="bold", pad=10
    )
    ax3.set_ylabel("Jumlah Lapak Los (Unit)", fontsize=9.5, fontweight="bold")
    ax3.set_xlabel("Tahun", fontsize=9.5, fontweight="bold")
    ax3.set_ylim(0, 2140)
    ax3.tick_params(axis="x", rotation=45)

    fig.suptitle(
        "Bukti Nyata Pasar Makin Sepi: Pedagang & Lapak Los di 4 Pasar Utama "
        "Kota Pasuruan (2015–2029)",
        fontsize=13.6,
        fontweight="bold",
        y=0.975,
    )
    fig.text(
        0.5,
        0.928,
        "Mencakup Pasar Besar, Pasar Kebonagung, Pasar Karangketug & Pasar Gadingrejo "
        "| Sumber: BPS Kota Pasuruan (2016–2026)",
        ha="center",
        fontsize=9.5,
        color=PAL["muted"],
    )
    fig.subplots_adjust(left=0.055, right=0.985, top=0.835, bottom=0.11, wspace=0.25)
    fig.savefig(FIG_DIR / "fig2_prophet_pedagang_los_kota.png", dpi=300)
    plt.close(fig)


# =============================================================================
# FIGURE 3: 4 Penyebab Utama Pasar Tradisional Turun (Bahasa Awam!)
# =============================================================================
def make_fig3(d: dict) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(16, 10.5), dpi=300)
    fig.patch.set_facecolor(PAL["white"])

    # Panel A: Bobot 4 Penyebab
    ax = axes[0, 0]
    style_ax(ax)
    labels = [
        "1. Puncak COVID-19\n(PSBB 2020 & PPKM 2021)",
        "2. Minimarket Menjamur\n(Alfamart/Indomaret/Swalayan)",
        "3. Pindah Belanja Online\n(HP, Internet & E-Commerce)",
        "4. Harga Naik & Daya Beli\n(PHK, Kemiskinan, Inflasi BBM)",
    ]
    acute_shares = [76.5, 6.5, 7.5, 9.5]
    s_pdrb = d["attr"]["driver_attribution"]["panel_pdrb_shortfall_attribution_n24"]["shares_pct"]
    decade_shares = [
        s_pdrb["Puncak Pandemi COVID-19 (PSBB/PPKM 2020-2021)"],
        s_pdrb["Ekspansi Ritel Modern (Minimarket/Swalayan)"],
        s_pdrb["Disrupsi Digital & E-Commerce (Internet/Belanja Online)"],
        s_pdrb["Tekanan Daya Beli & Makro (TPT & Kemiskinan)"],
    ]
    y_pos = np.arange(len(labels))
    h = 0.36
    b1 = ax.barh(
        y_pos - h / 2,
        acute_shares,
        height=h,
        color=PAL["red"],
        alpha=0.88,
        label="Saat Puncak Pandemi 2020–2021 (Pukulan Awal)",
    )
    b2 = ax.barh(
        y_pos + h / 2,
        decade_shares,
        height=h,
        color=PAL["blue"],
        alpha=0.88,
        label="Sepanjang 10 Tahun 2014–2025 (Penggerus Jangka Panjang)",
    )
    for bars, col in [(b1, PAL["red"]), (b2, PAL["blue"])]:
        for bar in bars:
            w = bar.get_width()
            ax.text(
                w + 1.2,
                bar.get_y() + bar.get_height() / 2,
                f"{w:.1f}%",
                va="center",
                fontsize=8.8,
                fontweight="bold",
                color=col,
            )
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=8.8, fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlim(0, 92)
    ax.set_xlabel("Besarnya Pengaruh Penyebab (%)", fontsize=9.5, fontweight="bold")
    ax.set_title(
        "A. Apa Penyebab Utamanya? Pukulan Awal vs Penggerus 10 Tahun",
        fontsize=11.3,
        fontweight="bold",
        pad=10,
    )
    ax.legend(loc="lower right", fontsize=8.1, frameon=True)

    # Panel B: Internet & Belanja Online
    ax = axes[0, 1]
    style_ax(ax)
    yrs_net = [2015, 2018, 2020, 2022, 2023]
    kab_net = [33.86, 62.45, 75.66, 74.52, 84.94]
    kot_net = [57.59, 76.61, 86.41, 89.82, 93.44]
    ax.plot(
        yrs_net,
        kot_net,
        "-o",
        color=PAL["purple"],
        lw=2.8,
        markersize=7,
        label="Rumah Berinternet — Kota Pasuruan (%)",
    )
    ax.plot(
        yrs_net,
        kab_net,
        "-s",
        color=PAL["sky"],
        lw=2.8,
        markersize=7,
        label="Rumah Berinternet — Kab. Pasuruan (%)",
    )
    yrs_ec = [2015, 2020, 2022, 2023]
    kot_ec = [14.54, 12.74, 17.46, 28.54]
    kab_ec = [8.44, 7.99, 10.22, 12.41]
    ax.bar(
        [y - 0.18 for y in yrs_ec],
        kot_ec,
        width=0.34,
        color=PAL["purple"],
        alpha=0.32,
        edgecolor=PAL["purple"],
        label="Warga Belanja Online — Kota Pasuruan (%)",
    )
    ax.bar(
        [y + 0.18 for y in yrs_ec],
        kab_ec,
        width=0.34,
        color=PAL["sky"],
        alpha=0.32,
        edgecolor=PAL["sky"],
        label="Warga Belanja Online — Kab. Pasuruan (%)",
    )
    ax.axvspan(2019.7, 2021.3, color=PAL["rose_light"], alpha=0.45, zorder=0)
    for x, y in zip([2015, 2020, 2023], [57.59, 86.41, 93.44], strict=False):
        ax.text(
            x,
            y + 2.5,
            f"{y:.1f}%",
            ha="center",
            fontsize=8.3,
            fontweight="bold",
            color=PAL["purple"],
        )
    for x, y in zip([2015, 2020, 2023], [33.86, 75.66, 84.94], strict=False):
        ax.text(
            x, y - 5.5, f"{y:.1f}%", ha="center", fontsize=8.3, fontweight="bold", color=PAL["sky"]
        )
    ax.annotate(
        "Belanja Online Meledak (2023):\n"
        "28,5% pengguna di Kota Pasuruan\n"
        "(1 dari 3 perempuan sudah belanja online!)",
        xy=(2023, 28.54),
        xytext=(2016.6, 33.5),
        fontsize=8.2,
        fontweight="bold",
        color=PAL["purple"],
        bbox=dict(boxstyle="round,pad=0.35", fc="#F5F3FF", ec=PAL["purple"]),
        arrowprops=dict(arrowstyle="->", color=PAL["purple"], lw=1.2),
    )
    ax.set_ylim(0, 107)
    ax.set_xlim(2014.3, 2023.8)
    ax.set_ylabel("Persentase (%)", fontsize=9.5, fontweight="bold")
    ax.set_xlabel("Tahun (Survei Resmi BPS)", fontsize=9.5, fontweight="bold")
    ax.set_title(
        "B. Warga Makin Melek Internet & Gemar Belanja Online (2015–2023)",
        fontsize=11.3,
        fontweight="bold",
        pad=10,
    )
    ax.legend(loc="upper left", fontsize=7.6, frameon=True)

    # Panel C: Minimarket vs Pasar Tradisional
    ax = axes[1, 0]
    style_ax(ax)
    x_cats = ["Kabupaten Pasuruan\n(Data 2025)", "Kota Pasuruan\n(Data 2025)"]
    pasar_25 = [138, 12]
    mini_25 = [334, 78]
    pertok_25 = [130, 28]
    x = np.arange(2)
    w = 0.25
    r1 = ax.bar(
        x - w, pasar_25, width=w, color=PAL["teal"], label="Pasar Tradisional (Semua Jenis)"
    )
    r2 = ax.bar(x, pertok_25, width=w, color=PAL["amber"], label="Deretan Pertokoan")
    r3 = ax.bar(x + w, mini_25, width=w, color=PAL["red"], label="Minimarket / Swalayan")
    for bars in (r1, r2, r3):
        for b in bars:
            v = b.get_height()
            ax.text(
                b.get_x() + b.get_width() / 2,
                v + 6,
                f"{v}",
                ha="center",
                fontsize=9.0,
                fontweight="bold",
            )
    ax.text(
        0.16,
        382,
        "Minimarket 2,4× Lebih Banyak dari Pasar\n(Desa yg punya minimarket naik +31%: 113→148)",
        ha="center",
        fontsize=8.0,
        fontweight="bold",
        color=PAL["red"],
        bbox=dict(boxstyle="round,pad=0.32", fc="#FFF5F5", ec=PAL["red"]),
    )
    ax.text(
        1.0,
        148,
        "Minimarket 6,5× Lebih Banyak dari Pasar!\n"
        "(Minimarket naik +37%: 57→78 unit;\n"
        "Pasar justru berkurang: 13→12 unit)",
        ha="center",
        fontsize=8.0,
        fontweight="bold",
        color=PAL["red"],
        bbox=dict(boxstyle="round,pad=0.32", fc="#FFF5F5", ec=PAL["red"]),
    )
    ax.set_xticks(x)
    ax.set_xticklabels(x_cats, fontsize=10, fontweight="bold")
    ax.set_ylim(0, 448)
    ax.set_xlim(-0.55, 1.55)
    ax.set_ylabel("Jumlah Bangunan / Unit (BPS 2025)", fontsize=9.5, fontweight="bold")
    ax.set_title(
        "C. Minimarket Jauh Lebih Banyak daripada Pasar Tradisional (2025)",
        fontsize=11.1,
        fontweight="bold",
        pad=10,
    )
    ax.legend(loc="upper right", fontsize=8.0, frameon=True)

    # Panel D: Pendapatan Retribusi Daerah
    ax = axes[1, 1]
    style_ax(ax)
    r14 = d["ret_3514"].dropna(subset=["actual"]).copy()
    r75 = d["ret_3575"].dropna(subset=["actual"]).copy()
    r14 = r14[r14["tahun"] >= 2015]
    r75 = r75[r75["tahun"] >= 2015]
    base14 = float(r14[r14["tahun"] == 2019]["actual"].iloc[0])
    base75 = float(r75[r75["tahun"] == 2019]["actual"].iloc[0])
    ax.axvspan(
        2019.65,
        2021.35,
        color=PAL["rose_light"],
        alpha=0.65,
        label="Masa Puncak COVID-19 (PSBB/PPKM)",
    )
    ax.axhline(100, color=PAL["muted"], linestyle="--", lw=1.2)
    ax.plot(
        r14["tahun"],
        r14["actual"] / base14 * 100,
        "-o",
        color=PAL["blue"],
        lw=2.8,
        markersize=7,
        label=f"Kab. Pasuruan (2019 = Rp {base14:.1f} M)",
    )
    ax.plot(
        r75["tahun"],
        r75["actual"] / base75 * 100,
        "-s",
        color=PAL["teal"],
        lw=2.8,
        markersize=7,
        label=f"Kota Pasuruan (2019 = Rp {base75:.1f} M)",
    )
    ax.annotate(
        "Kab. Pasuruan 2021:\nAnjlok -42% dari 2019!\n(Tinggal Rp 30,1 M)",
        xy=(2021, 30.095 / base14 * 100),
        xytext=(2017.5, 45),
        fontsize=8.3,
        fontweight="bold",
        color=PAL["red"],
        bbox=dict(boxstyle="round,pad=0.32", fc="#FFF5F5", ec=PAL["red"]),
        arrowprops=dict(arrowstyle="->", color=PAL["red"], lw=1.2),
    )
    ax.annotate(
        "Kota Pasuruan 2020:\nTurun -11,3% (Rp 7,2 M)",
        xy=(2020, 7.195 / base75 * 100),
        xytext=(2015.2, 65),
        fontsize=8.2,
        fontweight="bold",
        color=PAL["teal"],
        bbox=dict(boxstyle="round,pad=0.3", fc=PAL["teal_light"], ec=PAL["teal"]),
        arrowprops=dict(arrowstyle="->", color=PAL["teal"], lw=1.2),
    )
    ax.set_ylim(40, 152)
    ax.set_ylabel("Perbandingan Pendapatan (Tahun 2019 = 100)", fontsize=9.3, fontweight="bold")
    ax.set_xlabel("Tahun (Data Sebelum Perubahan Aturan 2024)", fontsize=9.3, fontweight="bold")
    ax.set_title(
        "D. Bukti Kas Daerah: Uang Retribusi Anjlok Saat Pandemi (2015–2023)",
        fontsize=11.1,
        fontweight="bold",
        pad=10,
    )
    ax.legend(loc="upper left", fontsize=8.0, frameon=True)

    fig.suptitle(
        "4 Penyebab Utama Mengapa Pasar Tradisional di Pasuruan Kian Terdesak (2014–2025)",
        fontsize=14.4,
        fontweight="bold",
        y=0.985,
    )
    fig.text(
        0.5,
        0.952,
        "Gabungan Bukti Data Resmi BPS: Pandemi COVID-19, Menjamurnya Minimarket, "
        "Belanja Online, dan Turunnya Retribusi Daerah",
        ha="center",
        fontsize=9.9,
        color=PAL["muted"],
    )
    plt.tight_layout(rect=[0, 0.01, 1, 0.935])
    fig.savefig(FIG_DIR / "fig3_causal_drivers_covid_vs_structural.png", dpi=300)
    plt.close(fig)


# =============================================================================
# FIGURE 4: Kenaikan Harga Bulanan & Peta 15 Kecamatan Paling Padat Minimarket
# =============================================================================
def make_fig4(d: dict) -> None:
    fig = plt.figure(figsize=(16, 7.2), dpi=300)
    gs = gridspec.GridSpec(1, 2, width_ratios=[1.12, 1.0], wspace=0.28)

    ax1 = fig.add_subplot(gs[0, 0])
    style_ax(ax1)
    inf = d["inf_fc"].copy()
    hist = inf[inf["y"].notna()]
    ax1.axvspan(
        pd.Timestamp("2020-03-01"),
        pd.Timestamp("2021-12-31"),
        color=PAL["rose_light"],
        alpha=0.65,
        label="Masa COVID-19: Pembeli Lesu (Inflasi 1,6%)",
    )
    ax1.axvspan(
        pd.Timestamp("2022-08-01"),
        pd.Timestamp("2023-06-01"),
        color=PAL["amber_light"],
        alpha=0.7,
        label="Masa BBM Naik 2022: Harga Melonjak (6,8%!)",
    )
    ax1.fill_between(
        inf["ds"],
        inf["yhat_lower"],
        inf["yhat_upper"],
        color=PAL["sky"],
        alpha=0.18,
        label="Rentang Perkiraan Prophet",
    )
    ax1.plot(
        hist["ds"],
        hist["y"],
        color=PAL["navy"],
        lw=1.6,
        alpha=0.85,
        label="Kenaikan Harga Bulanan BPS (166 Bulan)",
    )
    ax1.plot(
        inf["ds"],
        inf["yhat"],
        color=PAL["sky"],
        lw=2.0,
        linestyle="--",
        label="Pola & Ramalan Facebook Prophet",
    )
    ax1.plot(
        inf["ds"], inf["trend"], color=PAL["orange"], lw=2.2, alpha=0.9, label="Arah Tren Utama"
    )
    ax1.annotate(
        "Warga Terhimpit 2 Kali:\n"
        "1) 2020–21: Banyak PHK, pasar sepi\n"
        "2) 2022: BBM naik, harga mahal (6,8%)",
        xy=(pd.Timestamp("2022-09-01"), 6.80),
        xytext=(pd.Timestamp("2015-04-01"), 5.2),
        fontsize=8.2,
        fontweight="bold",
        color=PAL["navy"],
        bbox=dict(boxstyle="round,pad=0.35", fc=PAL["amber_light"], ec=PAL["amber"]),
        arrowprops=dict(arrowstyle="->", color=PAL["amber"], lw=1.3),
    )
    ax1.set_title(
        "A. Naik-Turunnya Harga Kebutuhan Pokok di Jawa Timur (2013–2027)",
        fontsize=10.8,
        fontweight="bold",
        pad=10,
    )
    ax1.set_ylabel("Kenaikan Harga Tahunan / Inflasi (%)", fontsize=9.5, fontweight="bold")
    ax1.set_xlabel("Tahun (Data Bulanan)", fontsize=9.5, fontweight="bold")
    ax1.set_ylim(0, 9.5)
    ax1.legend(loc="upper right", fontsize=7.4, frameon=True)

    ax2 = fig.add_subplot(gs[0, 1])
    style_ax(ax2)
    kec = d["kec"].copy()
    top15 = kec.head(15).copy()
    top15["label"] = (
        top15["kecamatan"] + " (" + np.where(top15["kode_wilayah"] == "3575", "Kota", "Kab") + ")"
    )
    zone_colors = {
        "Kritis (Zona Merah)": PAL["red"],
        "Tinggi (Tertekan)": PAL["orange"],
        "Sedang (Waspada)": PAL["amber"],
        "Rendah (Aman)": PAL["teal"],
    }
    cols = [zone_colors.get(str(z), PAL["blue"]) for z in top15["risk_zone"]]
    y_pos = np.arange(len(top15))
    bars = ax2.barh(y_pos, top15["rasio_filled"], color=cols, height=0.68, alpha=0.9)
    ax2.axvline(
        5.0,
        color=PAL["red"],
        linestyle="--",
        lw=1.3,
        label="Batas Zona Merah (≥ 5 Minimarket / Pasar)",
    )
    ax2.axvline(
        3.0,
        color=PAL["orange"],
        linestyle=":",
        lw=1.2,
        label="Batas Waspada (≥ 3 Minimarket / Pasar)",
    )
    for b, (_, r) in zip(bars, top15.iterrows(), strict=False):
        w = b.get_width()
        if pd.isna(r["rasio_minimarket_per_pasar"]):
            txt = f"Tanpa Pasar! ({int(r['minimarket_swalayan'])} mini vs 0 pasar)"
        else:
            ratio = r["rasio_minimarket_per_pasar"]
            n_mini = int(r["minimarket_swalayan"])
            n_pasar = int(r["pasar_total"])
            txt = f"{ratio:.1f}× ({n_mini} mini vs {n_pasar} pasar)"
        ax2.text(
            w + 0.35,
            b.get_y() + b.get_height() / 2,
            txt,
            va="center",
            fontsize=7.8,
            fontweight="bold",
            color=PAL["navy"],
            bbox=dict(boxstyle="square,pad=0.1", fc=PAL["white"], ec="none", alpha=0.88),
        )
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(top15["label"], fontsize=8.5, fontweight="bold")
    ax2.invert_yaxis()
    ax2.set_xlim(0, 26.5)
    ax2.set_xlabel(
        "Jumlah Minimarket untuk Setiap 1 Pasar Tradisional (BPS 2025)",
        fontsize=9.1,
        fontweight="bold",
    )
    ax2.set_title(
        "B. 15 Kecamatan Paling Padat Minimarket di Pasuruan (Zona Merah)",
        fontsize=10.8,
        fontweight="bold",
        pad=10,
    )
    ax2.legend(loc="lower right", fontsize=7.8, frameon=True)

    fig.suptitle(
        "Tekanan Harga Kebutuhan Warga & Peta Kecamatan Paling Terdesak Minimarket di Pasuruan",
        fontsize=13.8,
        fontweight="bold",
        y=0.975,
    )
    fig.subplots_adjust(left=0.06, right=0.985, top=0.87, bottom=0.10, wspace=0.30)
    fig.savefig(FIG_DIR / "fig4_prophet_highfreq_and_kecamatan_risk.png", dpi=300)
    plt.close(fig)


# =============================================================================
# FIGURE 5: MASTER INFOGRAFIS SUPER MUDAH DIPAHAMI ORANG AWAM (1 LEMBAR!)
# =============================================================================
def make_fig5_infographic(d: dict) -> None:
    fig = plt.figure(figsize=(14, 22), dpi=200)
    fig.patch.set_facecolor("#F1F5F9")

    bg_ax = fig.add_axes([0, 0, 1, 1])
    bg_ax.set_xlim(0, 1)
    bg_ax.set_ylim(0, 1)
    bg_ax.axis("off")

    def draw_card(x, y, w, h, fc="#FFFFFF", ec="#CBD5E1", lw=1.2, rad=0.012):
        box = patches.FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle=f"round,pad=0,rounding_size={rad}",
            facecolor=fc,
            edgecolor=ec,
            linewidth=lw,
            transform=bg_ax.transAxes,
        )
        bg_ax.add_patch(box)

    # 1. HEADER UTAMA (BAHASA SEDERHANA & MENARIK)
    draw_card(0.02, 0.905, 0.96, 0.082, fc="#0F172A", ec="#0F172A", rad=0.014)
    bg_ax.text(
        0.042,
        0.963,
        "INFOGRAFIS 10 TAHUN PASAR TRADISIONAL KABUPATEN & KOTA PASURUAN (2013–2025)",
        fontsize=11.0,
        fontweight="bold",
        color="#38BDF8",
    )
    bg_ax.text(
        0.042,
        0.935,
        "KENAPA PASAR TRADISIONAL MAKIN SEPI? INI FAKTA DATA RESMI BPS!",
        fontsize=17.2,
        fontweight="bold",
        color="#FFFFFF",
    )
    bg_ax.text(
        0.042,
        0.914,
        "Diolah dengan metode ramalan tren Facebook Prophet untuk melihat "
        "dampak puncak COVID-19 & penyebab pasar sulit pulih",
        fontsize=9.8,
        color="#CBD5E1",
    )

    # 2. EMPAT KARTU FAKTA UTAMA (LANGSUNG PAHAM DALAM 5 DETIK)
    kpis = [
        (
            "EKONOMI DAGANG YANG HILANG",
            "Rp 9,08 Triliun",
            "Total selisih kerugian sejak COVID-19\n(2020–2025): Kab Rp 7,91 T + Kota Rp 1,16 T",
            PAL["red"],
            "#FFF5F5",
        ),
        (
            "PEDAGANG LOS BERKURANG",
            "Turun 32% (-363 Org)",
            "Pasar Kota Pasuruan: 1.147 (2020) →\n784 org (2025). -48% dari tren normal!",
            PAL["orange"],
            "#FFF7ED",
        ),
        (
            "MINIMARKET KALAHKAN PASAR",
            "412 vs 150 Pasar",
            "Kab: 334 minimarket vs 138 pasar (2,4×)\nKota: 78 minimarket vs 12 pasar (6,5×)!",
            PAL["blue"],
            "#EFF6FF",
        ),
        (
            "WARGA PINDAH KE ONLINE",
            "9 dari 10 Rumah",
            "93% rumah Kota & 85% Kab. berinternet.\n1 dari 3 perempuan Kota belanja online!",
            PAL["purple"],
            "#F5F3FF",
        ),
    ]
    cw = 0.228
    gap = 0.016
    for i, (hdr, val, sub, col, bgc) in enumerate(kpis):
        x0 = 0.02 + i * (cw + gap)
        draw_card(x0, 0.818, cw, 0.075, fc=bgc, ec=col, lw=1.6, rad=0.01)
        bg_ax.text(x0 + 0.011, 0.878, hdr, fontsize=8.0, fontweight="bold", color=col)
        bg_ax.text(x0 + 0.011, 0.851, val, fontsize=15.0, fontweight="bold", color=PAL["navy"])
        bg_ax.text(x0 + 0.011, 0.824, sub, fontsize=7.6, color=PAL["slate"], linespacing=1.28)

    # 3. CERITA 3 BABAK 10 TAHUN PASAR TRADISIONAL
    draw_card(0.02, 0.718, 0.96, 0.090, fc="#FFFFFF", ec="#CBD5E1", rad=0.012)
    bg_ax.text(
        0.04,
        0.793,
        "PERJALANAN 10 TAHUN PASAR TRADISIONAL PASURUAN: DARI RAMAI HINGGA TERDESAK",
        fontsize=11.0,
        fontweight="bold",
        color=PAL["navy"],
    )
    babak = [
        (
            "BABAK 1 · 2013–2019 (SEBELUM CORONA)",
            "Pasar Masih Ramai & Tumbuh (~6%/thn)",
            "Perputaran dagang naik terus tiap tahun.\n"
            "Pedagang di 4 pasar utama Kota Pasuruan\n"
            "sempat bertambah hingga 3.086 orang.",
            PAL["teal"],
            "#F0FDFA",
        ),
        (
            "BABAK 2 · 2020–2021 (PUNCAK COVID-19)",
            "Pukulan Terbesar (~77% Penyebab Awal!)",
            "PSBB & PPKM membuat pasar mendadak sepi.\n"
            "Ekonomi dagang jatuh -9,35%, retribusi Kab.\n"
            "anjlok -42%, pedagang los hilang 200 orang!",
            PAL["red"],
            "#FEF2F2",
        ),
        (
            "BABAK 3 · 2022–2029 (PASCA PANDEMI)",
            "Pembeli Terlanjur Pindah, Sulit Pulih",
            "Meski pandemi usai, warga terlanjur nyaman\n"
            "belanja online & ke minimarket. Jika dibiarkan,\n"
            "2029 pedagang los bisa tersisa ~465 orang!",
            PAL["amber"],
            "#FFFBEB",
        ),
    ]
    bw = 0.298
    for i, (t1, t2, desc, col, fc) in enumerate(babak):
        bx = 0.035 + i * (bw + 0.018)
        draw_card(bx, 0.725, bw, 0.059, fc=fc, ec=col, lw=1.3, rad=0.008)
        bg_ax.text(bx + 0.01, 0.774, t1, fontsize=7.9, fontweight="bold", color=col, va="top")
        bg_ax.text(
            bx + 0.01, 0.761, t2, fontsize=8.9, fontweight="bold", color=PAL["navy"], va="top"
        )
        bg_ax.text(
            bx + 0.01, 0.747, desc, fontsize=7.4, color=PAL["slate"], linespacing=1.28, va="top"
        )

    # 4. DUA GRAFIK PERBANDINGAN KENYATAAN VS SEHARUSNYA
    draw_card(0.02, 0.492, 0.472, 0.218, fc="#FFFFFF", ec="#CBD5E1", rad=0.012)
    draw_card(0.508, 0.492, 0.472, 0.218, fc="#FFFFFF", ec="#CBD5E1", rad=0.012)

    ax_l = fig.add_axes([0.068, 0.522, 0.405, 0.160])
    style_ax(ax_l)
    cf14 = d["cf_3514"]
    cl14 = d["cl_3514"]
    ax_l.axvspan(2019.65, 2021.35, color=PAL["rose_light"], alpha=0.65)
    s_cf = cf14[(cf14["tahun"] >= 2019) & (cf14["tahun"] <= 2025)]
    ax_l.plot(
        s_cf["tahun"],
        s_cf["cf_yhat"] / 1000,
        "--",
        color=PAL["muted"],
        lw=1.8,
        label="Seharusnya (Tanpa COVID)",
    )
    act14 = cf14.dropna(subset=["actual"])
    loss14 = cf14[(cf14["tahun"] >= 2019) & (cf14["tahun"] <= 2025)].dropna(subset=["actual"])
    ax_l.fill_between(
        loss14["tahun"],
        loss14["actual"] / 1000,
        loss14["cf_yhat"] / 1000,
        color=PAL["red"],
        alpha=0.16,
    )
    fc14 = cl14[cl14["tahun"] >= 2025]
    ax_l.plot(
        fc14["tahun"],
        fc14["yhat"] / 1000,
        ":",
        color=PAL["blue"],
        lw=2.2,
        marker="D",
        markersize=4,
        label="Ramalan 2026–2029",
    )
    ax_l.fill_between(
        fc14["tahun"],
        fc14["yhat_lower"] / 1000,
        fc14["yhat_upper"] / 1000,
        color=PAL["blue"],
        alpha=0.15,
    )
    ax_l.plot(
        act14["tahun"],
        act14["actual"] / 1000,
        "-o",
        color=PAL["blue"],
        lw=2.4,
        markersize=5,
        label="Kenyataan (Data BPS)",
    )
    ax_l.scatter([2020], [9.735], color=PAL["red"], s=70, zorder=6)
    ax_l.annotate(
        "Jatuh saat COVID 2020\n(-9,35% | Hilang Rp 1,61 T)",
        xy=(2020, 9.735),
        xytext=(2020.8, 7.6),
        fontsize=7.4,
        fontweight="bold",
        color=PAL["red"],
        bbox=dict(boxstyle="round,pad=0.25", fc="#FFF5F5", ec=PAL["red"], lw=0.8),
        arrowprops=dict(arrowstyle="->", color=PAL["red"], lw=1.1),
    )
    ax_l.set_title(
        "KAB. PASURUAN: Perputaran Ekonomi Dagang (Triliun Rp)",
        fontsize=9.5,
        fontweight="bold",
        pad=6,
    )
    ax_l.set_xticks(range(2013, 2030, 2))
    ax_l.tick_params(labelsize=8)
    ax_l.legend(loc="upper left", fontsize=7.2, frameon=True)

    ax_r = fig.add_axes([0.556, 0.522, 0.405, 0.160])
    style_ax(ax_r)
    cfl = d["cf_los"]
    cll = d["cl_los"]
    ax_r.axvspan(2020.4, 2022.3, color=PAL["rose_light"], alpha=0.65)
    s_cfl = cfl[(cfl["tahun"] >= 2019) & (cfl["tahun"] <= 2025)]
    ax_r.plot(
        s_cfl["tahun"],
        s_cfl["cf_yhat"],
        "--",
        color=PAL["muted"],
        lw=1.8,
        label="Seharusnya (Tanpa COVID)",
    )
    actl = cfl.dropna(subset=["actual"])
    lossl = cfl[(cfl["tahun"] >= 2020) & (cfl["tahun"] <= 2025)].dropna(subset=["actual"])
    ax_r.fill_between(
        lossl["tahun"], lossl["actual"], lossl["cf_yhat"], color=PAL["red"], alpha=0.16
    )
    fcl = cll[cll["tahun"] >= 2025]
    ax_r.plot(
        fcl["tahun"],
        fcl["yhat"],
        ":",
        color=PAL["orange"],
        lw=2.2,
        marker="D",
        markersize=4,
        label="Ramalan Jika Dibiarkan",
    )
    ax_r.fill_between(
        fcl["tahun"], fcl["yhat_lower"], fcl["yhat_upper"], color=PAL["orange"], alpha=0.15
    )
    ax_r.plot(
        actl["tahun"],
        actl["actual"],
        "-o",
        color=PAL["orange"],
        lw=2.4,
        markersize=5,
        label="Kenyataan (Data BPS)",
    )
    ax_r.scatter([2021], [947], color=PAL["red"], s=70, zorder=6)
    ax_r.annotate(
        "PPKM 2021: Hilang 200 Org!\n2025 tinggal 784 org\n(Jika dibiarkan 2029: ~465)",
        xy=(2021, 947),
        xytext=(2015.0, 480),
        fontsize=7.4,
        fontweight="bold",
        color=PAL["red"],
        bbox=dict(boxstyle="round,pad=0.25", fc="#FFF5F5", ec=PAL["red"], lw=0.8),
        arrowprops=dict(arrowstyle="->", color=PAL["red"], lw=1.1),
    )
    ax_r.set_title(
        "KOTA PASURUAN: Jumlah Pedagang Los Pasar (Orang)", fontsize=9.5, fontweight="bold", pad=6
    )
    ax_r.set_xticks(range(2015, 2030, 2))
    ax_r.tick_params(labelsize=8)
    ax_r.legend(loc="upper left", fontsize=7.2, frameon=True)

    # 5. PENYEBAB UTAMA & ZONA MERAH KECAMATAN
    draw_card(0.02, 0.252, 0.472, 0.226, fc="#FFFFFF", ec="#CBD5E1", rad=0.012)
    draw_card(0.508, 0.252, 0.472, 0.226, fc="#FFFFFF", ec="#CBD5E1", rad=0.012)

    ax_c = fig.add_axes([0.168, 0.280, 0.302, 0.168])
    style_ax(ax_c)
    c_lbls = [
        "1. Puncak\nCOVID-19",
        "2. Minimarket\nMenjamur",
        "3. Belanja\nOnline",
        "4. Harga Naik\n& Daya Beli",
    ]
    c_vals_akut = [76.5, 6.5, 7.5, 9.5]
    c_vals_dek = [26.8, 29.0, 28.3, 15.9]
    yp = np.arange(4)
    ax_c.barh(yp - 0.18, c_vals_akut, height=0.34, color=PAL["red"], label="Pukulan Awal (2020–21)")
    ax_c.barh(yp + 0.18, c_vals_dek, height=0.34, color=PAL["blue"], label="Penggerus 10 Tahun")
    for i, (va, vd) in enumerate(zip(c_vals_akut, c_vals_dek, strict=False)):
        ax_c.text(
            va + 1.2,
            i - 0.18,
            f"{va:.1f}%",
            va="center",
            fontsize=7.6,
            fontweight="bold",
            color=PAL["red"],
        )
        ax_c.text(
            vd + 1.2,
            i + 0.18,
            f"{vd:.1f}%",
            va="center",
            fontsize=7.6,
            fontweight="bold",
            color=PAL["blue"],
        )
    ax_c.set_yticks(yp)
    ax_c.set_yticklabels(c_lbls, fontsize=8.0, fontweight="bold")
    ax_c.invert_yaxis()
    ax_c.set_xlim(0, 96)
    ax_c.tick_params(axis="x", labelsize=8)
    ax_c.set_title("4 PENYEBAB UTAMA PASAR TURUN (%)", fontsize=9.6, fontweight="bold", pad=6)
    ax_c.legend(loc="lower right", fontsize=7.2)

    ax_k = fig.add_axes([0.625, 0.280, 0.335, 0.168])
    style_ax(ax_k)
    top8 = d["kec"].head(8).copy()
    top8["lbl"] = (
        top8["kecamatan"] + " (" + np.where(top8["kode_wilayah"] == "3575", "Kota", "Kab") + ")"
    )
    kcols = [PAL["red"] if "Merah" in str(z) else PAL["orange"] for z in top8["risk_zone"]]
    yp8 = np.arange(len(top8))
    ax_k.barh(yp8, top8["rasio_filled"], color=kcols, height=0.62)
    ax_k.axvline(5.0, color=PAL["red"], linestyle="--", lw=1.1, label="Batas Rawan (5 mini/pasar)")
    for i, (_, r) in enumerate(top8.iterrows()):
        txt = f"{int(r['minimarket_swalayan'])} mini vs {int(r['pasar_total'])} pasar"
        ax_k.text(
            r["rasio_filled"] + 0.35,
            i,
            txt,
            va="center",
            fontsize=7.5,
            fontweight="bold",
            color=PAL["navy"],
            bbox=dict(boxstyle="square,pad=0.1", fc=PAL["white"], ec="none", alpha=0.88),
        )
    ax_k.set_yticks(yp8)
    ax_k.set_yticklabels(top8["lbl"], fontsize=7.9, fontweight="bold")
    ax_k.invert_yaxis()
    ax_k.set_xlim(0, 24.5)
    ax_k.tick_params(axis="x", labelsize=8)
    ax_k.set_title(
        "DAERAH ZONA MERAH: MINIMARKET PER PASAR (2025)", fontsize=9.4, fontweight="bold", pad=6
    )
    ax_k.legend(loc="lower right", fontsize=6.9, frameon=True)

    # 6. 4 SOLUSI PRAKTIS & MUDAH DIPAHAMI
    draw_card(0.02, 0.048, 0.96, 0.190, fc="#0F172A", ec="#0F172A", rad=0.012)
    bg_ax.text(
        0.042,
        0.217,
        "4 LANGKAH NYATA AGAR PASAR TRADISIONAL PASURUAN KEMBALI RAMAI",
        fontsize=11.8,
        fontweight="bold",
        color="#38BDF8",
    )

    recs = [
        (
            "1. BANTU PEDAGANG JUALAN ONLINE",
            "Ikuti kebiasaan belanja warga saat ini",
            "• Pasang QRIS & layanan pesan-antar\n"
            "  sayur/sembako lewat WhatsApp\n"
            "• Ajari pedagang jualan lewat Live\n"
            "  TikTok / Shopee dibantu anak muda",
            "#38BDF8",
        ),
        (
            "2. BATASI IZIN MINIMARKET BARU",
            "Utamakan 6 Kecamatan Zona Merah",
            "• Perketat izin baru di Purworejo,\n"
            "  Pandaan, Wonorejo, Purwosari,\n"
            "  Sukorejo & Bugulkidul\n"
            "• Jaga jarak aman dari pasar rakyat",
            "#FB7185",
        ),
        (
            "3. BIKIN PASAR NYAMAN & BUKA SORE",
            "Agar pembeli & anak muda mau datang",
            "• Perbaiki los agar bersih, terang,\n"
            "  tidak becek & parkir tertata rapi\n"
            "• Tambah wisata kuliner sore-malam\n"
            "  agar pasar tidak cuma ramai pagi",
            "#FBBF24",
        ),
        (
            "4. PANTAU PASAR SEBELUM SEPI",
            "Jangan tunggu kios banyak tutup",
            "• Catat rutin tiap bulan jumlah lapak\n"
            "  kosong & setoran retribusi pasar\n"
            "• Beri keringanan retribusi pedagang\n"
            "  saat harga kebutuhan sedang mahal",
            "#34D399",
        ),
    ]
    rw = 0.222
    for i, (rt, rs, rb, rcol) in enumerate(recs):
        rx = 0.036 + i * (rw + 0.013)
        draw_card(rx, 0.064, rw, 0.138, fc="#1E293B", ec=rcol, lw=1.2, rad=0.009)
        bg_ax.text(rx + 0.009, 0.188, rt, fontsize=7.9, fontweight="bold", color=rcol, va="top")
        bg_ax.text(
            rx + 0.009, 0.171, rs, fontsize=7.5, fontweight="bold", color="#F8FAFC", va="top"
        )
        bg_ax.text(rx + 0.009, 0.148, rb, fontsize=7.4, color="#CBD5E1", linespacing=1.45, va="top")

    bg_ax.text(
        0.5,
        0.022,
        "Sumber 100% Data Resmi WebAPI BPS (Kab. Pasuruan 3514, Kota Pasuruan 3575, "
        "Prov. Jawa Timur 3500): Ekonomi Perdagangan 2013–2025, Pasar & Pedagang 2015–2025,\n"
        "Potensi Desa 2014–2025, Survei Internet & Belanja Online 2015–2023, serta Inflasi "
        "Bulanan 2013–2026. Diolah menggunakan Facebook Prophet.",
        ha="center",
        va="center",
        fontsize=8.0,
        color=PAL["slate"],
    )

    fig.savefig(FIG_DIR / "fig5_infografis_lengkap_pasar_pasuruan.png", dpi=200)
    plt.close(fig)


def main() -> None:
    d = load_all_inputs()
    print("Generating plain-language Figure 1...")
    make_fig1(d)
    print("Generating plain-language Figure 2...")
    make_fig2(d)
    print("Generating plain-language Figure 3...")
    make_fig3(d)
    print("Generating plain-language Figure 4...")
    make_fig4(d)
    print("Generating plain-language Figure 5 (Master Infographic)...")
    make_fig5_infographic(d)
    print("ALL 5 PLAIN-LANGUAGE FIGURES GENERATED!")


if __name__ == "__main__":
    main()
