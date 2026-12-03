"""Step 01: Complete BPS WebAPI catalog scan of:
1. All 413 dynamic variables in domain 3500 (Provinsi Jawa Timur)
2. All 307 dynamic variables in domain 3575 (Kota Pasuruan)
3. All 396 static tables in domain 3514 (Kabupaten Pasuruan)
4. All annual publications (2015-2026) matching 'Dalam Angka', 'Pasar', 'Perdagangan',
   'Potensi Desa', 'E-Commerce' in 3514, 3575, 3500
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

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
SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "PasarPasuruanAnalytics/1.0"})


def bps_get(path: str) -> dict:
    url = f"{BASE_URL}/{path}/key/{API_KEY}/"
    for attempt in range(1, 4):
        try:
            r = SESSION.get(url, timeout=25)
            r.raise_for_status()
            time.sleep(0.15)
            return r.json()
        except Exception as e:
            if attempt == 3:
                return {"status": "ERROR", "error": str(e)}
            time.sleep(attempt)
    return {"status": "ERROR"}


def fetch_all(model: str, domain: str) -> list[dict]:
    items = []
    first = bps_get(f"list/model/{model}/domain/{domain}/lang/ind/page/1")
    if first.get("status") != "OK" or first.get("data-availability") != "available":
        return items
    d = first.get("data", [])
    pages = int(d[0].get("pages", 1))
    items.extend(d[1])
    for p in range(2, pages + 1):
        res = bps_get(f"list/model/{model}/domain/{domain}/lang/ind/page/{p}")
        if res.get("status") == "OK" and res.get("data-availability") == "available":
            items.extend(res["data"][1])
    return items


def fetch_pubs_by_year(domain: str, years: range) -> list[dict]:
    pubs = []
    for y in years:
        p = 1
        while p <= 10:
            res = bps_get(f"list/model/publication/domain/{domain}/lang/ind/year/{y}/page/{p}")
            if res.get("status") != "OK" or res.get("data-availability") != "available":
                break
            d = res.get("data", [])
            if not isinstance(d, list) or len(d) < 2:
                break
            pages = int(d[0].get("pages", 1))
            for it in d[1]:
                t = str(it.get("title", "")).lower()
                if any(
                    k in t
                    for k in [
                        "dalam angka",
                        "pasar",
                        "perdagangan",
                        "potensi desa",
                        "podes",
                        "e-commerce",
                        "ecommerce",
                        "distribusi",
                        "statistik daerah",
                        "indikator ekonomi",
                        "pdrb",
                    ]
                ):
                    it["_query_year"] = y
                    pubs.append(it)
            if p >= pages:
                break
            p += 1
    return pubs


def main() -> None:
    print("1) Scanning ALL dynamic vars for 3500 (42 pages)...")
    vars_3500 = fetch_all("var", "3500")
    (CAT / "all_vars_3500.json").write_text(
        json.dumps(vars_3500, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"   3500 vars: {len(vars_3500)}")

    print("2) Scanning ALL dynamic vars for 3575 (31 pages)...")
    vars_3575 = fetch_all("var", "3575")
    (CAT / "all_vars_3575.json").write_text(
        json.dumps(vars_3575, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"   3575 vars: {len(vars_3575)}")

    print("3) Scanning ALL static tables for 3514 (40 pages)...")
    st_3514 = fetch_all("statictable", "3514")
    (CAT / "all_statictable_3514_full.json").write_text(
        json.dumps(st_3514, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"   3514 static tables: {len(st_3514)}")

    print("4) Scanning key publications (2015-2026) for 3514, 3575, 3500...")
    for dom in ["3514", "3575", "3500"]:
        pubs = fetch_pubs_by_year(dom, range(2015, 2027))
        # deduplicate by pub_id
        uniq = {p["pub_id"]: p for p in pubs}
        pub_list = list(uniq.values())
        (CAT / f"key_publications_{dom}.json").write_text(
            json.dumps(pub_list, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(f"   {dom} key pubs (2015-2026): {len(pub_list)}")

    # Print relevant summary
    for dom, items in [("3500", vars_3500), ("3575", vars_3575)]:
        print(f"\n=== RELEVANT VARS IN {dom} ===")
        for v in items:
            txt = (str(v.get("title", "")) + " " + str(v.get("sub_name", ""))).lower()
            if any(
                t in txt
                for t in [
                    "pasar",
                    "minimarket",
                    "swalayan",
                    "toko",
                    "dagang",
                    "sarana",
                    "ekonomi",
                    "internet",
                    "e-commerce",
                    "pdrb",
                    "inflasi",
                    "koperasi",
                    "usaha",
                    "restoran",
                    "warung",
                    "kios",
                    "los",
                    "podes",
                    "covid",
                    "konsumsi",
                ]
            ):
                print(
                    f"  [VAR {v.get('var_id')}] ({v.get('sub_name')}) "
                    f"{v.get('title')} [{v.get('unit')}]"
                )

    print("\n=== ALL 3514 STATIC TABLES MATCHING MARKET/TRADE/ECON ===")
    for s in st_3514:
        txt = (str(s.get("title", "")) + " " + str(s.get("subj", ""))).lower()
        if any(
            t in txt
            for t in [
                "pasar",
                "minimarket",
                "swalayan",
                "toko",
                "dagang",
                "sarana",
                "ekonomi",
                "internet",
                "e-commerce",
                "koperasi",
                "usaha",
                "restoran",
                "warung",
                "kios",
                "los",
                "podes",
                "retribusi",
                "pad",
                "pendapatan",
            ]
        ):
            print(
                f"  [ST {s.get('table_id')}] {s.get('updt_date')} "
                f"({s.get('subj')}) {s.get('title')}"
            )

    for dom in ["3514", "3575", "3500"]:
        pubs = json.loads((CAT / f"key_publications_{dom}.json").read_text(encoding="utf-8"))
        print(f"\n=== KEY 'DALAM ANGKA' / 'PASAR' / 'PODES' / 'PERDAGANGAN' PUBS IN {dom} ===")
        for p in sorted(pubs, key=lambda x: str(x.get("rl_date", "")), reverse=True):
            t = str(p.get("title", ""))
            tl = t.lower()
            if ("kecamatan" not in tl) and any(
                k in tl
                for k in [
                    "dalam angka",
                    "pasar",
                    "perdagangan",
                    "potensi desa",
                    "podes",
                    "e-commerce",
                    "ecommerce",
                    "pdrb",
                    "indikator ekonomi",
                ]
            ):
                print(
                    f"  [PUB {p.get('pub_id')}] {p.get('rl_date')} | {t} | pdf={bool(p.get('pdf'))}"
                )


if __name__ == "__main__":
    main()
