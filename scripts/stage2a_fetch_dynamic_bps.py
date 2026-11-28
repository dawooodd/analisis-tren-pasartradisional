"""Stage 2A: Staged extraction of BPS WebAPI dynamic variables (model/data).

Respects BPS WebAPI v1 constraints:
- Queries `model/th` first to obtain exact `th_id` list
- Filters years >= 2013 (full decade+ coverage)
- Chunks requests strictly at MAX 3 years per call (`chunk_size = 3`)
- Uses polite 1.2s delay & exponential backoff on HTTP 429
- Caches completed CSVs so reruns are idempotent and resumable
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from bps_parser import parse_dynamic_bps_data  # noqa: E402

ENV_PATH = ROOT / ".env"
if ENV_PATH.exists():
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

API_KEY = os.environ["BPS_API_KEY"]
BASE_URL = "https://webapi.bps.go.id/v1/api"
RAW_DIR = ROOT / "data" / "raw" / "bps" / "dynamic"
PARSED_DIR = ROOT / "data" / "interim" / "bps_dynamic"
RAW_DIR.mkdir(parents=True, exist_ok=True)
PARSED_DIR.mkdir(parents=True, exist_ok=True)

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "PasarPasuruanAnalytics/1.0 (academic research)"})

BATCHES: dict[str, list[tuple[str, str, str]]] = {
    "batch1_pasar_podes": [
        ("3500", "532", "podes_sarana_perdagangan_akomodasi"),
        ("3500", "538", "podes_sarana_penunjang_ekonomi"),
        ("3500", "655", "podes_koperasi"),
        ("3500", "656", "podes_bank"),
        ("3500", "536", "podes_industri_mikro_kecil"),
    ],
    "batch2_pdrb_kab": [
        ("3514", "146", "kab_pdrb_triwulan_adhk_2022_2025"),
        ("3514", "178", "kab_pdrb_triwulan_adhk_2026"),
        ("3514", "155", "kab_pdrb_triwulan_pengeluaran_adhk_2022_2025"),
        ("3514", "184", "kab_pdrb_triwulan_pengeluaran_adhk_2026"),
        ("3514", "168", "kab_pdrb_tahunan_adhk_17kat"),
        ("3514", "170", "kab_pdrb_tahunan_growth_17kat"),
        ("3514", "31", "kab_pdrb_tahunan_adhk_seri2010_old"),
        ("3514", "48", "kab_pdrb_tahunan_growth_seri2010_old"),
        ("3514", "165", "kab_pdrb_tahunan_pengeluaran_adhk"),
        ("3514", "38", "kab_pdrb_tahunan_pengeluaran_adhk_old"),
    ],
    "batch2_pdrb_kota": [
        ("3575", "432", "kota_pdrb_triwulan_adhk_2022_2025"),
        ("3575", "452", "kota_pdrb_triwulan_adhk_2026"),
        ("3575", "425", "kota_pdrb_triwulan_pengeluaran_adhk_2022_2025"),
        ("3575", "459", "kota_pdrb_triwulan_pengeluaran_adhk_2026"),
        ("3575", "333", "kota_pdrb_tahunan_adhk_17kat"),
        ("3575", "335", "kota_pdrb_tahunan_growth_17kat"),
        ("3575", "328", "kota_pdrb_tahunan_pengeluaran_adhk"),
        ("3575", "414", "kota_pdrb_perkapita_adhb"),
        ("3575", "415", "kota_pdrb_perkapita_adhk"),
    ],
    "batch3_digital_macro": [
        ("3514", "122", "kab_rt_akses_internet"),
        ("3514", "132", "kab_penduduk5_akses_internet"),
        ("3514", "125", "kab_penduduk5_pakai_hp"),
        ("3575", "404", "kota_penduduk5_akses_internet"),
        ("3575", "403", "kota_penduduk_miliki_hp"),
        ("3514", "77", "kab_tpt"),
        ("3514", "68", "kab_penduduk_bekerja"),
        ("3514", "103", "kab_kemiskinan_pct"),
        ("3514", "192", "kab_pengeluaran_perkapita_tahun"),
        ("3575", "304", "kota_tpt"),
        ("3575", "370", "kota_penduduk_bekerja_lapangan_usaha"),
        ("3575", "280", "kota_kemiskinan_pct"),
        ("3575", "282", "kota_pengeluaran_makanan_nonmakanan"),
        ("3500", "550", "jatim_indeks_tendensi_konsumen_triwulan"),
        ("3500", "626", "jatim_pdrb_triwulan_adhk_kabkota"),
        ("3500", "326", "jatim_pdrb_adhk_kabkota"),
        ("3500", "327", "jatim_pdrb_perkapita_adhb_kabkota"),
        ("3500", "527", "jatim_growth_ekonomi_kabkota"),
        ("3500", "575", "jatim_pengeluaran_perkapita_kabkota"),
        ("3500", "54", "jatim_tpt_kabkota"),
        ("3500", "497", "jatim_kemiskinan_pct_kabkota"),
        ("3500", "375", "jatim_penduduk_kabkota"),
        ("3500", "46", "jatim_inflasi_yoy_bulanan"),
    ],
}


def api_get(path: str, delay_s: float = 1.1) -> dict[str, Any]:
    url = f"{BASE_URL}/{path}/key/{API_KEY}/"
    for attempt in range(1, 6):
        try:
            r = SESSION.get(url, timeout=35)
            if r.status_code == 429:
                wait = min(65.0, 15.0 * attempt)
                print(f"    [429] Rate limited, sleeping {wait:.0f}s (attempt {attempt}/5)...")
                time.sleep(wait)
                continue
            if r.status_code == 400:
                return {"status": "BAD_REQUEST", "body": r.text[:250]}
            r.raise_for_status()
            data = r.json()
            time.sleep(delay_s)
            return data
        except Exception as e:
            if attempt == 5:
                return {"status": "ERROR", "error": str(e)}
            time.sleep(3.0 * attempt)
    return {"status": "ERROR"}


def get_available_th_ids(
    domain: str, var_id: str, delay_s: float, min_year: int = 2013
) -> list[dict[str, Any]]:
    all_th: list[dict[str, Any]] = []
    p = 1
    while p <= 10:
        res = api_get(f"list/model/th/domain/{domain}/var/{var_id}/page/{p}", delay_s=delay_s)
        if res.get("status") != "OK" or res.get("data-availability") != "available":
            break
        d = res.get("data", [])
        if not isinstance(d, list) or len(d) < 2:
            break
        pages = int(d[0].get("pages", 1))
        all_th.extend(d[1])
        if p >= pages:
            break
        p += 1

    # Filter to >= min_year if parseable, and sort ascending by th_id
    filtered = []
    for item in all_th:
        m = re.search(r"(\d{4})", str(item.get("th", "")))
        yr = int(m.group(1)) if m else 9999
        if yr >= min_year:
            filtered.append((int(item["th_id"]), str(item.get("th", "")), item))
    filtered.sort(key=lambda x: x[0])
    return [x[2] for x in filtered]


def fetch_var_complete(
    domain: str, var_id: str, delay_s: float = 1.1
) -> tuple[list[dict[str, Any]], pd.DataFrame, list[str]]:
    th_list = get_available_th_ids(domain, var_id, delay_s=delay_s, min_year=2013)
    if not th_list:
        return [], pd.DataFrame(), []

    th_ids = [str(t["th_id"]) for t in th_list]
    th_labels = [str(t.get("th", "")) for t in th_list]

    payloads: list[dict[str, Any]] = []
    dfs: list[pd.DataFrame] = []
    # Strictly MAX 3 years per BPS WebAPI request!
    chunk_size = 3
    for i in range(0, len(th_ids), chunk_size):
        chunk = ";".join(th_ids[i : i + chunk_size])
        res = api_get(
            f"list/model/data/lang/ind/domain/{domain}/var/{var_id}/th/{chunk}", delay_s=delay_s
        )
        if res.get("status") == "OK" and res.get("data-availability") == "available":
            payloads.append(res)
            df_part = parse_dynamic_bps_data(res, domain=domain)
            if not df_part.empty:
                dfs.append(df_part)
        else:
            print(
                f"    [WARN] chunk {chunk} returned {res.get('status')} {res.get('body', '')[:120]}"
            )

    full_df = pd.concat(dfs, ignore_index=True).drop_duplicates() if dfs else pd.DataFrame()
    return payloads, full_df, th_labels


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch", required=True, help="Comma-separated batch names or 'all'")
    parser.add_argument("--delay", type=float, default=1.1, help="Delay between requests (s)")
    parser.add_argument("--force", action="store_true", help="Re-fetch even if CSV exists")
    args = parser.parse_args()

    manifest_path = PARSED_DIR / "dynamic_manifest.json"
    existing_manifest: dict[str, dict[str, Any]] = {}
    if manifest_path.exists():
        for rec in json.loads(manifest_path.read_text(encoding="utf-8")):
            existing_manifest[f"{rec['domain']}_{rec['var_id']}"] = rec

    selected = (
        list(BATCHES.keys()) if args.batch == "all" else [b.strip() for b in args.batch.split(",")]
    )

    for batch_name in selected:
        items = BATCHES[batch_name]
        print(f"\n================ {batch_name} ({len(items)} vars) ================")
        for domain, var_id, slug in items:
            csv_path = PARSED_DIR / f"{domain}_var{var_id}_{slug}.csv"
            raw_path = RAW_DIR / f"{domain}_var{var_id}_{slug}.json"
            if not args.force and csv_path.exists() and csv_path.stat().st_size > 150:
                df = pd.read_csv(csv_path)
                years = (
                    sorted(df["tahun_label"].astype(str).unique().tolist())
                    if "tahun_label" in df.columns
                    else []
                )
                cached = True
                status = "OK"
            else:
                payloads, df, years = fetch_var_complete(domain, var_id, delay_s=args.delay)
                cached = False
                status = "OK" if not df.empty else "EMPTY"
                if payloads:
                    raw_path.write_text(
                        json.dumps(payloads, indent=2, ensure_ascii=False), encoding="utf-8"
                    )
                if not df.empty:
                    df.to_csv(csv_path, index=False)

            rec = {
                "batch": batch_name,
                "domain": domain,
                "var_id": var_id,
                "slug": slug,
                "status": status,
                "rows": len(df),
                "years": years,
                "cached": cached,
            }
            existing_manifest[f"{domain}_{var_id}"] = rec
            yr_str = f"{min(years)}..{max(years)} ({len(years)})" if years else "NONE"
            print(
                f"  [{domain}:{var_id:>3}] {slug:<44} status={status:<5} "
                f"rows={len(df):>6} | yrs={yr_str} {'(cache)' if cached else ''}"
            )

        manifest_path.write_text(
            json.dumps(list(existing_manifest.values()), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    ok_cnt = sum(1 for m in existing_manifest.values() if m["rows"] > 0)
    print(f"\n=== Batch Run Complete: {ok_cnt}/{len(existing_manifest)} variables have data ===")


if __name__ == "__main__":
    main()
