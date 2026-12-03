"""Unit and integrity tests for the Pasuruan traditional market analysis pipeline."""

from __future__ import annotations

import ast
from pathlib import Path

from bps_parser import extract_years_from_payload, parse_dynamic_bps_data

ROOT = Path(__file__).resolve().parents[1]

EXPECTED_SCRIPTS = [
    "bps_parser.py",
    "01_scan_catalog.py",
    "02_fetch_dynamic.py",
    "03_fetch_static.py",
    "04_extract_pdfs.py",
    "05_parse_tables.py",
    "06_build_panel.py",
    "07_prophet_models.py",
    "08_driver_attribution.py",
    "09_generate_visuals.py",
]


def test_parse_dynamic_bps_data_valid_payload() -> None:
    payload = {
        "status": "OK",
        "data-availability": "available",
        "labelvervar": "<b>Kabupaten/Kota</b>",
        "vervar": [{"val": 3514, "label": "Kabupaten &amp; Pasuruan"}],
        "var": [{"val": 168, "label": "PDRB ADHK", "unit": "Miliar Rupiah"}],
        "turvar": [{"val": 0, "label": "Tidak Ada"}],
        "tahun": [
            {"val": 120, "label": "2020"},
            {"val": 125, "label": "2025*"},
        ],
        "turtahun": [{"val": 0, "label": "Tahunan"}],
        "datacontent": {
            "351416801200": 9734.8,
            "351416801250": "12976.1",
        },
    }

    df = parse_dynamic_bps_data(payload, domain="3514")

    assert len(df) == 2
    assert list(df["tahun"]) == [2020.0, 2025.0]
    assert list(df["value_num"]) == [9734.8, 12976.1]
    assert df.loc[0, "labelvervar"] == "Kabupaten/Kota"
    assert df.loc[0, "vervar_label"] == "Kabupaten & Pasuruan"
    assert df.loc[0, "domain"] == "3514"


def test_parse_dynamic_bps_data_empty_or_unavailable() -> None:
    assert parse_dynamic_bps_data({"status": "ERROR"}).empty
    assert parse_dynamic_bps_data({"status": "OK", "data-availability": "list-not-available"}).empty
    assert parse_dynamic_bps_data(
        {"status": "OK", "data-availability": "available", "datacontent": {}}
    ).empty


def test_extract_years_from_payload() -> None:
    payload = {"tahun": [{"val": 119, "label": "2019"}, {"val": 120, "label": "<b>2020</b>"}]}
    assert extract_years_from_payload(payload) == ["2019", "2020"]
    assert extract_years_from_payload({}) == []


def test_pipeline_scripts_present_and_valid_syntax() -> None:
    scripts_dir = ROOT / "scripts"
    actual_py = sorted(p.name for p in scripts_dir.glob("*.py"))
    assert actual_py == sorted(EXPECTED_SCRIPTS)

    for script_name in EXPECTED_SCRIPTS:
        source = (scripts_dir / script_name).read_text(encoding="utf-8")
        ast.parse(source, filename=script_name)


def test_reports_deliverables_present() -> None:
    reports_dir = ROOT / "reports"
    expected_files = [
        reports_dir / "laporan_analisis_prophet_pasuruan.md",
        reports_dir / "infografis_interaktif.html",
        reports_dir / "figures" / "fig1_prophet_pdrb_covid_shock.png",
        reports_dir / "figures" / "fig2_prophet_pedagang_los_kota.png",
        reports_dir / "figures" / "fig3_causal_drivers_covid_vs_structural.png",
        reports_dir / "figures" / "fig4_prophet_highfreq_and_kecamatan_risk.png",
        reports_dir / "figures" / "fig5_infografis_lengkap_pasar_pasuruan.png",
    ]
    for path in expected_files:
        assert path.is_file() and path.stat().st_size > 0, f"Missing or empty report output: {path}"
