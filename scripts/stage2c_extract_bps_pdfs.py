"""Stage 2C: Discover remaining 'Kabupaten Pasuruan Dalam Angka' (2017-2026) and
'Statistik Potensi Desa Kabupaten Pasuruan' publications via BPS WebAPI, download
official BPS PDFs (Kota Pasuruan Dalam Angka, Kab. Pasuruan Dalam Angka, PODES Jatim),
and extract exact traditional market, trader/kios/los, and minimarket tables using PyMuPDF.
"""

from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path
from typing import Any

import pymupdf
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
CAT = ROOT / "data" / "raw" / "bps" / "catalog"
PDF_DIR = ROOT / "data" / "raw" / "bps" / "pdfs"
EXTRACT_DIR = ROOT / "data" / "interim" / "bps_pdfs"
PDF_DIR.mkdir(parents=True, exist_ok=True)
EXTRACT_DIR.mkdir(parents=True, exist_ok=True)

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "PasarPasuruanAnalytics/1.0 (academic research)"})


def api_get(path: str, delay_s: float = 1.2) -> dict[str, Any]:
    url = f"{BASE_URL}/{path}/key/{API_KEY}/"
    for attempt in range(1, 5):
        try:
            r = SESSION.get(url, timeout=35)
            if r.status_code == 429:
                wait = min(60.0, 15.0 * attempt)
                print(f"    [429] Sleeping {wait:.0f}s on {path}...")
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


def find_kab_pasuruan_pubs() -> list[dict[str, Any]]:
    """Find Kabupaten Pasuruan Dalam Angka (2015-2026) and Statistik Potensi Desa (3514)."""
    cache_path = CAT / "kab_pasuruan_target_pubs.json"
    if cache_path.exists() and cache_path.stat().st_size > 100:
        return json.loads(cache_path.read_text(encoding="utf-8"))

    found: dict[str, dict[str, Any]] = {}
    # Load existing 3514 key pubs first
    kp = CAT / "key_publications_3514.json"
    if kp.exists():
        for it in json.loads(kp.read_text(encoding="utf-8")):
            t = str(it.get("title", "")).lower()
            if "kecamatan" not in t and (
                "dalam angka" in t
                or "potensi desa" in t
                or "podes" in t
                or "pasar" in t
                or "perdagangan" in t
            ):
                found[it["pub_id"]] = it

    # Query domain 3514 publications in Feb (02 - Dalam Angka),
    # Aug (08 - older Dalam Angka), Dec (12 - PODES) for 2017-2026
    for y in range(2017, 2027):
        for m in ["02", "03", "08", "12"]:
            res = api_get(
                f"list/model/publication/domain/3514/lang/ind/month/{m}/year/{y}/page/1",
                delay_s=1.0,
            )
            if res.get("status") != "OK" or res.get("data-availability") != "available":
                continue
            d = res.get("data", [])
            if isinstance(d, list) and len(d) >= 2:
                for it in d[1]:
                    t = str(it.get("title", "")).lower()
                    if "kecamatan" not in t and any(
                        k in t
                        for k in [
                            "dalam angka",
                            "potensi desa",
                            "podes",
                            "pasar",
                            "perdagangan",
                            "pdrb",
                        ]
                    ):
                        found[it["pub_id"]] = it
                        print(f"  [FOUND 3514] {it.get('rl_date')} | {it.get('title')}")

    # Also check 3500 Provinsi Jawa Timur Dalam Angka (Feb 2020-2026)
    for y in range(2018, 2027):
        for m in ["02", "08"]:
            res = api_get(
                f"list/model/publication/domain/3500/lang/ind/month/{m}/year/{y}/page/1",
                delay_s=1.0,
            )
            if res.get("status") != "OK" or res.get("data-availability") != "available":
                continue
            d = res.get("data", [])
            if isinstance(d, list) and len(d) >= 2:
                for it in d[1]:
                    t = str(it.get("title", "")).lower()
                    if "jawa timur dalam angka" in t:
                        it["_domain"] = "3500"
                        found[it["pub_id"]] = it
                        print(f"  [FOUND 3500] {it.get('rl_date')} | {it.get('title')}")

    pub_list = list(found.values())
    cache_path.write_text(json.dumps(pub_list, indent=2, ensure_ascii=False), encoding="utf-8")
    return pub_list


def collect_all_target_pdfs() -> list[dict[str, str]]:
    """Gather exact PDF list for:
    1. Statistik Potensi Desa Provinsi Jawa Timur 2021, 2024, 2025 (3500)
    2. Statistik Potensi Desa Kota Pasuruan 2020, 2024, 2025 (3575)
    3. Kota Pasuruan Dalam Angka 2018-2026 (3575)
    4. Kabupaten Pasuruan Dalam Angka 2015-2026 + PODES 3514
    """
    targets: dict[str, dict[str, str]] = {}

    def add_pub(pub: dict[str, Any], tag: str) -> None:
        url = str(pub.get("pdf") or "")
        if not url.startswith("http"):
            return
        title = str(pub.get("title", "")).strip()
        pid = str(pub.get("pub_id", ""))
        safe = re.sub(r"[^a-zA-Z0-9]+", "_", title).strip("_")[:80]
        targets[pid] = {
            "pub_id": pid,
            "tag": tag,
            "title": title,
            "rl_date": str(pub.get("rl_date", "")),
            "pdf_url": url,
            "filename": f"{tag}_{safe}.pdf",
        }

    # 3500 PODES from deep_market_discovery.json
    dm = json.loads((CAT / "deep_market_discovery.json").read_text(encoding="utf-8"))
    for p in dm["3500"]["publication"]:
        t = str(p.get("title", "")).lower()
        if "statistik potensi desa provinsi jawa timur" in t and any(
            y in t for y in ["2021", "2024", "2025"]
        ):
            add_pub(p, "3500_podes")

    # 3575 Kota Pasuruan Dalam Angka & PODES
    kp75 = json.loads((CAT / "key_publications_3575.json").read_text(encoding="utf-8"))
    for p in kp75:
        t = str(p.get("title", "")).lower()
        if "kecamatan" in t:
            continue
        if "kota pasuruan dalam angka" in t or "potensi desa" in t or "(podes)" in t:
            # Skip duplicate 2020 "Penyediaan Data..." if regular exists, or keep both
            add_pub(p, "3575")

    # 3514 Kab Pasuruan Dalam Angka & PODES + 3500 Jatim Dalam Angka
    kab_pubs = find_kab_pasuruan_pubs()
    for p in kab_pubs:
        t = str(p.get("title", "")).lower()
        if "kabupaten pasuruan dalam angka" in t or "potensi desa" in t or "podes" in t:
            add_pub(p, "3514")
        elif "jawa timur dalam angka" in t and any(
            y in t for y in ["2020", "2022", "2024", "2025", "2026"]
        ):
            add_pub(p, "3500_jatimda")

    return list(targets.values())


def download_and_scan_pdf(item: dict[str, str]) -> dict[str, Any]:
    pdf_path = PDF_DIR / item["filename"]
    if not pdf_path.exists() or pdf_path.stat().st_size < 5000:
        print(f"  Downloading {item['filename']}...")
        for attempt in range(1, 4):
            try:
                r = SESSION.get(item["pdf_url"], timeout=90, stream=True)
                if r.status_code == 429:
                    time.sleep(20 * attempt)
                    continue
                r.raise_for_status()
                with open(pdf_path, "wb") as f:
                    for chunk in r.iter_content(chunk_size=65536):
                        f.write(chunk)
                time.sleep(1.0)
                break
            except Exception as e:
                print(f"    [WARN] Download failed ({attempt}): {e}")
                time.sleep(4 * attempt)

    if not pdf_path.exists() or pdf_path.stat().st_size < 5000:
        return {"filename": item["filename"], "status": "DOWNLOAD_FAILED", "matched_pages": []}

    # Scan pages for pasar tradisional/rakyat, minimarket, swalayan, kios, pedagang, sarana dagang
    hits: list[dict[str, Any]] = []
    try:
        doc = pymupdf.open(pdf_path)
        for i, page in enumerate(doc):
            txt = page.get_text("text")
            tl = txt.lower()
            # Filter out TOC/daftar isi noise by requiring numeric content + market keywords
            if (
                any(
                    k in tl
                    for k in [
                        "pasar dengan bangunan permanen",
                        "pasar tradisional",
                        "pasar rakyat",
                        "minimarket/swalayan",
                        "jumlah pasar",
                        "banyaknya pasar",
                        "lokasi pasar",
                        "pedagang pasar",
                        "sarana perdagangan",
                        "kelompok pertokoan",
                        "pasar umum",
                        "retribusi pasar",
                    ]
                )
                and len(re.findall(r"\d+", txt)) >= 8
            ):
                hits.append({"page": i + 1, "text": txt})
        doc.close()
    except Exception as e:
        return {"filename": item["filename"], "status": f"PARSE_ERROR: {e}", "matched_pages": []}

    out_txt = EXTRACT_DIR / f"{pdf_path.stem}_market_pages.txt"
    with open(out_txt, "w", encoding="utf-8") as f:
        f.write(f"TITLE: {item['title']} (release: {item['rl_date']})\n")
        f.write(f"MATCHED PAGES: {len(hits)}\n\n")
        for h in hits:
            f.write(f"================ PAGE {h['page']} ================\n")
            f.write(h["text"])
            f.write("\n\n")

    print(f"  [SCANNED] {item['filename']:<65} -> {len(hits):>3} market pages")
    return {
        "filename": item["filename"],
        "title": item["title"],
        "rl_date": item["rl_date"],
        "status": "OK",
        "matched_pages_count": len(hits),
        "extract_file": str(out_txt),
    }


def main() -> None:
    print("=== Step 2C-1: Discovering remaining Kab. Pasuruan & Jatim Dalam Angka PDFs ===")
    targets = collect_all_target_pdfs()
    print(f"Total target official BPS PDFs: {len(targets)}")
    for t in sorted(targets, key=lambda x: (x["tag"], x["rl_date"])):
        print(f"  [{t['tag']}] {t['rl_date']} | {t['title']}")

    print("\n=== Step 2C-2: Downloading & extracting market tables from official BPS PDFs ===")
    summary = []
    for t in sorted(targets, key=lambda x: (x["tag"], x["rl_date"])):
        res = download_and_scan_pdf(t)
        summary.append(res)

    (EXTRACT_DIR / "pdf_extraction_manifest.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("\n=== Stage 2C Complete ===")


if __name__ == "__main__":
    main()
