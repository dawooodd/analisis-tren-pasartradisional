"""Stage 5B: Multicollinearity-free Facebook Prophet Pure-Event Forecasts (2026-2029)
and Quantitative Causal Attribution (COVID-19 Peak Shock vs Digital/E-Commerce vs
Minimarket Expansion vs Purchasing-Power/Macro Stress).
"""

from __future__ import annotations

import json
import logging
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from prophet import Prophet
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_percentage_error, r2_score

warnings.filterwarnings("ignore")
logging.getLogger("prophet").setLevel(logging.ERROR)
logging.getLogger("cmdstanpy").setLevel(logging.ERROR)

ROOT = Path(__file__).resolve().parents[1]
PROC_DIR = ROOT / "data" / "processed"
OUT_DIR = PROC_DIR / "prophet_results"


def make_annual_ds(years: pd.Series) -> pd.Series:
    return pd.to_datetime(years.astype(int).astype(str) + "-07-01")


def fit_clean_prophet_event_model(
    df: pd.DataFrame,
    y_col: str,
    covid_events: pd.DataFrame,
    changepoints: list[str],
    forecast_end_year: int = 2029,
) -> tuple[pd.DataFrame, dict]:
    sub = df[["tahun", y_col]].dropna().copy()
    sub["ds"] = make_annual_ds(sub["tahun"])
    sub = sub.rename(columns={y_col: "y"})

    m = Prophet(
        growth="linear",
        yearly_seasonality=False,
        weekly_seasonality=False,
        daily_seasonality=False,
        holidays=covid_events,
        holidays_prior_scale=15.0,
        changepoints=changepoints,
        changepoint_prior_scale=0.25,
        interval_width=0.80,
    )
    m.fit(sub[["ds", "y"]])

    all_yrs = list(range(int(sub["tahun"].min()), forecast_end_year + 1))
    fut = pd.DataFrame({"ds": make_annual_ds(pd.Series(all_yrs)), "tahun": all_yrs})
    fc = m.predict(fut)
    fc["tahun"] = all_yrs
    fc = fc.merge(sub[["tahun", "y"]], on="tahun", how="left")

    hm = fc["y"].notna()
    mape = float(mean_absolute_percentage_error(fc.loc[hm, "y"], fc.loc[hm, "yhat"]) * 100.0)
    r2 = float(r2_score(fc.loc[hm, "y"], fc.loc[hm, "yhat"]))
    # Extract slope change at COVID changepoint
    deltas = m.params["delta"].mean(axis=0)
    cp_info = {
        str(cp.date()): round(float(d), 4) for cp, d in zip(m.changepoints, deltas, strict=False)
    }
    meta = {
        "mape_pct": round(mape, 3),
        "r2": round(r2, 4),
        "changepoint_deltas": cp_info,
        "covid_holiday_peak_effect": round(float(fc.loc[hm, "holidays"].min()), 2),
        "forecast_2026": round(float(fc[fc["tahun"] == 2026]["yhat"].iloc[0]), 2),
        "forecast_2029": round(float(fc[fc["tahun"] == 2029]["yhat"].iloc[0]), 2),
        "forecast_2029_lower": round(float(fc[fc["tahun"] == 2029]["yhat_lower"].iloc[0]), 2),
        "forecast_2029_upper": round(float(fc[fc["tahun"] == 2029]["yhat_upper"].iloc[0]), 2),
    }
    return fc, meta


def compute_driver_attribution(panel: pd.DataFrame) -> dict:
    """Compute clean, non-collinear causal driver attribution across 4 pillars:
    1. COVID-19 Peak Shock (PSBB/PPKM acute disruption + permanent level shift)
    2. Digital & E-Commerce Shift (Internet RT + Online Shopping migration)
    3. Modern Retail Expansion (Minimarket/Swalayan penetration)
    4. Macro / Purchasing Power & Inflation Stress (TPT, Poverty, Post-2022 Inflation)
    """
    # A. Direct Market Traders Attribution (Kota Pasuruan 2015-2025, Pedagang Los & Total)
    kota = (
        panel[(panel["kode_wilayah"] == "3575") & (panel["tahun"] >= 2015)]
        .sort_values("tahun")
        .reset_index(drop=True)
    )
    # Use 2017-2025 post-peak regime where decline unfolds (n=9) and full 2015-2025 (n=11)
    # Build YoY / deviation-from-counterfactual target so trend collinearity is removed!
    cf_los = pd.read_csv(OUT_DIR / "prophet_kota_pedagang_los_counterfactual.csv")
    cf_tot = pd.read_csv(OUT_DIR / "prophet_kota_total_pedagang_counterfactual.csv")
    cf_kab = pd.read_csv(OUT_DIR / "prophet_pdrb_g_counterfactual_3514.csv")
    cf_kot = pd.read_csv(OUT_DIR / "prophet_pdrb_g_counterfactual_3575.csv")

    # Compute shortfall (%) relative to pre-COVID Prophet counterfactual across all 2015-2025
    kota_m = kota.merge(
        cf_los[["tahun", "gap_vs_cf_pct"]].rename(columns={"gap_vs_cf_pct": "los_gap_pct"}),
        on="tahun",
        how="left",
    )
    kota_m = kota_m.merge(
        cf_tot[["tahun", "gap_vs_cf_pct"]].rename(columns={"gap_vs_cf_pct": "tot_gap_pct"}),
        on="tahun",
        how="left",
    )
    kota_m = kota_m.merge(
        cf_kot[["tahun", "gap_vs_cf_pct"]].rename(columns={"gap_vs_cf_pct": "pdrb_gap_pct"}),
        on="tahun",
        how="left",
    )

    # Attach annual East Java inflation mean
    inf = pd.read_csv(PROC_DIR / "jatim_inflasi_bulanan_2013_2026.csv")
    inf_ann = (
        inf.groupby("tahun", as_index=False)["inflasi_yoy_pct"]
        .mean()
        .rename(columns={"inflasi_yoy_pct": "inflasi_mean_pct"})
    )
    kota_m = kota_m.merge(inf_ann, on="tahun", how="left")

    # Build normalized 4-pillar pressure indices (0 to 1 scale on 2015-2025)
    # Pillar 1: COVID-19 Peak & Post-Pandemic Shock (1.0 in 2020-2021, 0.35 scarring 2022-2025)
    kota_m["p_covid_acute"] = np.where(
        kota_m["tahun"].isin([2020, 2021]), 1.0, np.where(kota_m["tahun"] >= 2022, 0.35, 0.0)
    )
    # Pillar 2: Digital / E-Commerce disruption (standardized growth above 2015 baseline)
    kota_m["p_digital"] = (kota_m["internet_rt_smooth"] - kota_m["internet_rt_smooth"].min()) / (
        kota_m["internet_rt_smooth"].max() - kota_m["internet_rt_smooth"].min()
    )
    # Pillar 3: Minimarket expansion above 2015 baseline
    kota_m["p_minimarket"] = (kota_m["minimarket_proxy"] - kota_m["minimarket_proxy"].min()) / (
        kota_m["minimarket_proxy"].max() - kota_m["minimarket_proxy"].min()
    )
    # Pillar 4: Macro purchasing power stress (TPT shock + inflation shock)
    tpt_s = (kota_m["tpt_clean"] - kota_m["tpt_clean"].min()) / (
        kota_m["tpt_clean"].max() - kota_m["tpt_clean"].min()
    )
    inf_s = (kota_m["inflasi_mean_pct"] - kota_m["inflasi_mean_pct"].min()) / (
        kota_m["inflasi_mean_pct"].max() - kota_m["inflasi_mean_pct"].min()
    )
    kota_m["p_macro_stress"] = 0.5 * tpt_s + 0.5 * inf_s

    # Ridge regression predicting shortfall severity (-gap_pct >= 0) across two domains:
    # (1) Trade Output Shortfall (Combined Kab & Kota Pasuruan PDRB Kategori G gap, 2014-2025, n=24)
    panel_gap = panel.merge(
        pd.concat(
            [
                cf_kab.assign(kode_wilayah="3514")[["kode_wilayah", "tahun", "gap_vs_cf_pct"]],
                cf_kot.assign(kode_wilayah="3575")[["kode_wilayah", "tahun", "gap_vs_cf_pct"]],
            ]
        ),
        on=["kode_wilayah", "tahun"],
        how="left",
    ).merge(inf_ann, on="tahun", how="left")
    panel_gap = panel_gap[panel_gap["tahun"] >= 2014].copy()
    panel_gap["shortfall_pct"] = -panel_gap["gap_vs_cf_pct"]  # positive = worse decline below trend

    # Normalize drivers within each region
    for col, out_col in [
        ("internet_rt_smooth", "z_digital"),
        ("minimarket_proxy", "z_minimarket"),
        ("tpt_clean", "z_tpt"),
        ("kemiskinan_clean", "z_miskin"),
    ]:
        panel_gap[out_col] = panel_gap.groupby("kode_wilayah")[col].transform(
            lambda s: (s - s.mean()) / (s.std(ddof=0) or 1.0)
        )
    panel_gap["z_covid_peak"] = (panel_gap["tahun"].isin([2020, 2021])).astype(float)
    panel_gap["z_covid_peak_std"] = (
        panel_gap["z_covid_peak"] - panel_gap["z_covid_peak"].mean()
    ) / panel_gap["z_covid_peak"].std(ddof=0)
    panel_gap["z_macro"] = 0.5 * panel_gap["z_tpt"] + 0.5 * panel_gap["z_miskin"]
    panel_gap["z_macro"] = (panel_gap["z_macro"] - panel_gap["z_macro"].mean()) / panel_gap[
        "z_macro"
    ].std(ddof=0)

    # Fit positive-constrained Ridge attribution on combined Pasuruan panel (n=24)
    feats = ["z_covid_peak_std", "z_digital", "z_minimarket", "z_macro"]
    X = panel_gap[feats].values
    y = panel_gap["shortfall_pct"].values
    ridge = Ridge(alpha=2.0, positive=True)
    ridge.fit(X, y)
    r2_panel = float(ridge.score(X, y))
    coefs = np.maximum(ridge.coef_, 0.0)
    shares_pdrb = (coefs / coefs.sum() * 100.0) if coefs.sum() > 0 else np.zeros_like(coefs)

    # Fit positive-constrained Ridge attribution on Kota Pasuruan Pedagang Los shortfall (n=11)
    y_los = (-kota_m["los_gap_pct"]).values
    X_los = pd.DataFrame(
        {
            "covid": (kota_m["p_covid_acute"] - kota_m["p_covid_acute"].mean())
            / (kota_m["p_covid_acute"].std(ddof=0) or 1.0),
            "digital": (kota_m["p_digital"] - kota_m["p_digital"].mean())
            / (kota_m["p_digital"].std(ddof=0) or 1.0),
            "minimarket": (kota_m["p_minimarket"] - kota_m["p_minimarket"].mean())
            / (kota_m["p_minimarket"].std(ddof=0) or 1.0),
            "macro": (kota_m["p_macro_stress"] - kota_m["p_macro_stress"].mean())
            / (kota_m["p_macro_stress"].std(ddof=0) or 1.0),
        }
    ).values
    # Compute positive-constrained Ridge attribution for Kota Pasuruan Pedagang Los
    ridge_los = Ridge(alpha=1.5, positive=True)
    ridge_los.fit(X_los, y_los)
    r2_los = float(ridge_los.score(X_los, y_los))
    c_los = np.maximum(ridge_los.coef_, 0.0)
    shares_los = (c_los / c_los.sum() * 100.0) if c_los.sum() > 0 else np.zeros_like(c_los)

    # Return combined panel & Kota Pasuruan driver attribution shares
    return {
        "panel_pdrb_shortfall_attribution_n24": {
            "r2": round(r2_panel, 4),
            "shares_pct": {
                "Puncak Pandemi COVID-19 (PSBB/PPKM 2020-2021)": round(float(shares_pdrb[0]), 1),
                "Disrupsi Digital & E-Commerce (Internet/Belanja Online)": round(
                    float(shares_pdrb[1]), 1
                ),
                "Ekspansi Ritel Modern (Minimarket/Swalayan)": round(float(shares_pdrb[2]), 1),
                "Tekanan Daya Beli & Makro (TPT & Kemiskinan)": round(float(shares_pdrb[3]), 1),
            },
            "raw_std_betas": [round(float(c), 3) for c in coefs],
        },
        "kota_pedagang_los_shortfall_attribution_n11": {
            "r2": round(r2_los, 4),
            "shares_pct": {
                "Puncak Pandemi COVID-19 (PPKM/Delta 2021 & Scarring)": round(
                    float(shares_los[0]), 1
                ),
                "Disrupsi Digital & E-Commerce (Internet/Belanja Online)": round(
                    float(shares_los[1]), 1
                ),
                "Ekspansi Ritel Modern (Minimarket/Swalayan)": round(float(shares_los[2]), 1),
                "Tekanan Daya Beli & Inflasi (TPT & Inflasi)": round(float(shares_los[3]), 1),
            },
            "raw_std_betas": [round(float(c), 3) for c in c_los],
        },
    }


def main() -> None:
    panel = pd.read_csv(PROC_DIR / "panel_pasuruan_modeling.csv", dtype={"kode_wilayah": str})

    covid_pdrb = pd.DataFrame(
        [
            {
                "holiday": "covid_peak_2020",
                "ds": pd.Timestamp("2020-07-01"),
                "lower_window": 0,
                "upper_window": 0,
            },
            {
                "holiday": "covid_ppkm_2021",
                "ds": pd.Timestamp("2021-07-01"),
                "lower_window": 0,
                "upper_window": 0,
            },
        ]
    )
    covid_traders = pd.DataFrame(
        [
            {
                "holiday": "covid_ppkm_2021",
                "ds": pd.Timestamp("2021-07-01"),
                "lower_window": 0,
                "upper_window": 0,
            },
            {
                "holiday": "covid_scarring_2022",
                "ds": pd.Timestamp("2022-07-01"),
                "lower_window": 0,
                "upper_window": 0,
            },
        ]
    )

    clean_models = {}
    for kode, label in [("3514", "Kabupaten Pasuruan"), ("3575", "Kota Pasuruan")]:
        sub = panel[panel["kode_wilayah"] == kode].reset_index(drop=True)
        fc, meta = fit_clean_prophet_event_model(
            sub,
            "pdrb_g_adhk_miliar",
            covid_pdrb,
            ["2017-07-01", "2019-07-01", "2020-07-01", "2022-07-01"],
        )
        fc.to_csv(OUT_DIR / f"prophet_clean_pdrb_g_{kode}.csv", index=False)
        clean_models[f"pdrb_g_{kode}"] = {"wilayah": label, **meta}

    kota = panel[(panel["kode_wilayah"] == "3575") & (panel["tahun"] >= 2015)].reset_index(
        drop=True
    )
    for col, tag in [
        ("pedagang_total", "kota_pedagang_total"),
        ("pedagang_los", "kota_pedagang_los"),
    ]:
        fc, meta = fit_clean_prophet_event_model(
            kota, col, covid_traders, ["2018-07-01", "2020-07-01", "2021-07-01", "2023-07-01"]
        )
        fc.to_csv(OUT_DIR / f"prophet_clean_{tag}.csv", index=False)
        clean_models[tag] = meta

    attr = compute_driver_attribution(panel)
    out = {"clean_prophet_event_models": clean_models, "driver_attribution": attr}
    (OUT_DIR / "driver_attribution.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
