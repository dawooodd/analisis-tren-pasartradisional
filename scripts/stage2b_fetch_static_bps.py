"""Stage 2B: Fetch BPS WebAPI static tables (`view/model/statictable`) for:
1. Traditional market / pedagang / kios / los / minimarket tables (3575 & 3500)
2. Household internet access & online shopping (Beli/Jual Barang/Jasa) 2015-2023 (3575 & 3500)
Parses HTML tables cleanly and archives raw JSON + HTML + CSV.
"""

from __future__ import annotations

import html
import json
import os
import time
from io import StringIO
from pathlib import Path
from typing import Any

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = ROOT / ".env"
if ENV_PATH.exists():
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

API_KEY = os.environ["BPS_API_KEY"]
BASE_URL = "https://webapi.bps.go.id/v1/api"
RAW_DIR = ROOT / "data" / "raw" / "bps" / "static"
PARSED_DIR = ROOT / "data" / "interim" / "bps_static"
RAW_DIR.mkdir(parents=True, exist_ok=True)
PARSED_DIR.mkdir(parents=True, exist_ok=True)

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "PasarPasuruanAnalytics/1.0 (academic research)"})

STATIC_TABLES: list[tuple[str, str, str]] = [
    # Pasar / Pedagang / Kios / Los / Minimarket Kota Pasuruan & Jatim
    ("3575", "665", "kota_luas_ruko_los_kios_pasar_2013"),
    ("3575", "1153", "kota_pasar_permanen_semipermanen_2014"),
    ("3575", "1152", "kota_minimarket_warung_restoran_2014"),
    ("3575", "1372", "kota_pedagang_lokasi_pasar_2015"),
    ("3575", "1632", "kota_pedagang_lokasi_pasar_2016"),
    ("3575", "2026", "kota_pedagang_lokasi_pasar_2017"),
    ("3575", "2027", "kota_luas_los_kios_ruko_pasar_2017"),
    ("3575", "2106", "kota_gadingrejo_pedagang_pasar_2016"),
    ("3500", "1757", "jatim_podes_pertokoan_pasar_2018"),
    # Internet Rumah Tangga & Tujuan Belanja Online 2015-2023 (38 Kab/Kota Jatim)
    ("3575", "1410", "jatim_rt_internet_2015"),
    ("3575", "1414", "jatim_tujuan_internet_2015"),
    ("3575", "1619", "jatim_rt_internet_2016"),
    ("3575", "1623", "jatim_tujuan_internet_2016"),
    ("3575", "1785", "jatim_rt_internet_2017"),
    ("3575", "1789", "jatim_tujuan_internet_2017"),
    ("3575", "2341", "jatim_rt_internet_2018"),
    ("3575", "2878", "jatim_penduduk_internet_2019"),
    ("3575", "2867", "jatim_rt_internet_2020"),
    ("3575", "2874", "jatim_tujuan_internet_2020"),
    ("3500", "2926", "jatim_rt_internet_2022"),
    ("3500", "2891", "jatim_tujuan_beli_jual_internet_2022"),
    ("3500", "3135", "jatim_rt_internet_2023"),
    ("3500", "3140", "jatim_tujuan_internet_2023"),
]


def fetch_static(domain: str, tid: str, delay_s: float = 1.2) -> dict[str, Any]:
    url = f"{BASE_URL}/view/model/statictable/domain/{domain}/lang/ind/id/{tid}/key/{API_KEY}/"
    for attempt in range(1, 5):
        try:
            r = SESSION.get(url, timeout=35)
            if r.status_code == 429:
                wait = min(60.0, 15.0 * attempt)
                print(f"    [429] Sleeping {wait:.0f}s on {domain}:ST{tid}...")
                time.sleep(wait)
                continue
            r.raise_for_status()
            data = r.json()
            time.sleep(delay_s)
            return data
        except Exception as e:
            if attempt == 4:
                return {"status": "ERROR", "error": str(e)}
            time.sleep(3.0 * attempt)
    return {"status": "ERROR"}


def main() -> None:
    manifest = []
    for domain, tid, slug in STATIC_TABLES:
        raw_path = RAW_DIR / f"{domain}_st{tid}_{slug}.json"
        if raw_path.exists() and raw_path.stat().st_size > 200:
            payload = json.loads(raw_path.read_text(encoding="utf-8"))
            cached = True
        else:
            payload = fetch_static(domain, tid)
            cached = False
            if payload.get("status") == "OK":
                raw_path.write_text(
                    json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
                )

        data_obj = payload.get("data") or {}
        table_html = html.unescape(str(data_obj.get("table", "") or ""))
        title = str(data_obj.get("title", ""))
        excel_url = str(data_obj.get("excel", "") or "")
        rows_count = 0
        if table_html.strip():
            (PARSED_DIR / f"{domain}_st{tid}_{slug}.html").write_text(table_html, encoding="utf-8")
            try:
                dfs = pd.read_html(StringIO(table_html))
                if dfs:
                    # Save largest table
                    best = max(dfs, key=lambda d: d.size)
                    best.to_csv(PARSED_DIR / f"{domain}_st{tid}_{slug}.csv", index=False)
                    rows_count = len(best)
            except Exception as e:
                print(f"    [WARN] HTML parse error on {slug}: {e}")

        rec = {
            "domain": domain,
            "table_id": tid,
            "slug": slug,
            "title": title,
            "rows": rows_count,
            "has_excel": bool(excel_url),
            "cached": cached,
        }
        manifest.append(rec)
        print(
            f"  [{domain}:ST{tid:>4}] {slug:<42} rows={rows_count:>4} "
            f"excel={bool(excel_url)} {'(cache)' if cached else ''}"
        )

    (PARSED_DIR / "static_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    parsed_ok = sum(1 for m in manifest if m["rows"] > 0)
    print(f"\n=== Stage 2B Static Tables Complete: {parsed_ok}/{len(manifest)} parsed ===")


if __name__ == "__main__":
    main()
