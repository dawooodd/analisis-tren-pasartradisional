"""Reusable BPS WebAPI parser utilities for both dynamic tables (model/data)
and static tables (view/model/statictable HTML & Excel).
"""

from __future__ import annotations

import html
import re
from typing import Any

import pandas as pd


def _clean_html(text: Any) -> str:
    if text is None:
        return ""
    s = html.unescape(str(text))
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def parse_dynamic_bps_data(payload: dict[str, Any], domain: str = "") -> pd.DataFrame:
    """Parse BPS WebAPI `list/model/data/domain/{d}/var/{v}` JSON payload into a tidy DataFrame.

    BPS datacontent keys follow the concatenation:
        f"{vervar_val}{var_val}{turvar_val}{tahun_val}{turtahun_val}"
    where turtahun_val may be "0" when not applicable, and turvar_val may be "0".
    """
    if not isinstance(payload, dict) or payload.get("status") != "OK":
        return pd.DataFrame()
    if payload.get("data-availability") != "available":
        return pd.DataFrame()

    datacontent: dict[str, Any] = payload.get("datacontent") or {}
    if not datacontent:
        return pd.DataFrame()

    vervars = payload.get("vervar") or []
    vars_list = payload.get("var") or []
    turvars = payload.get("turvar") or [{"val": 0, "label": ""}]
    tahuns = payload.get("tahun") or []
    turtahuns = payload.get("turtahun") or [{"val": 0, "label": ""}]

    labelvervar = _clean_html(payload.get("labelvervar", "vervar"))

    rows: list[dict[str, Any]] = []
    for vv in vervars:
        vv_id = str(vv["val"])
        vv_label = _clean_html(vv.get("label", ""))
        for vr in vars_list:
            vr_id = str(vr["val"])
            vr_label = _clean_html(vr.get("label", ""))
            vr_unit = _clean_html(vr.get("unit", ""))
            for tv in turvars:
                tv_id = str(tv["val"])
                tv_label = _clean_html(tv.get("label", ""))
                for th in tahuns:
                    th_id = str(th["val"])
                    th_label = _clean_html(th.get("label", ""))
                    for tt in turtahuns:
                        tt_id = str(tt["val"])
                        tt_label = _clean_html(tt.get("label", ""))
                        key = f"{vv_id}{vr_id}{tv_id}{th_id}{tt_id}"
                        if key in datacontent:
                            val = datacontent[key]
                            rows.append(
                                {
                                    "domain": domain,
                                    "var_id": vr_id,
                                    "var_label": vr_label,
                                    "unit": vr_unit,
                                    "labelvervar": labelvervar,
                                    "vervar_id": vv_id,
                                    "vervar_label": vv_label,
                                    "turvar_id": tv_id,
                                    "turvar_label": tv_label,
                                    "tahun_id": th_id,
                                    "tahun_label": th_label,
                                    "turtahun_id": tt_id,
                                    "turtahun_label": tt_label,
                                    "value": val,
                                }
                            )

    df = pd.DataFrame(rows)
    if not df.empty:
        # Try to extract 4-digit year cleanly
        df["tahun"] = df["tahun_label"].str.extract(r"(\d{4})").astype(float)
        df["value_num"] = pd.to_numeric(df["value"], errors="coerce")
    return df


def extract_years_from_payload(payload: dict[str, Any]) -> list[str]:
    tahuns = payload.get("tahun") or []
    return [_clean_html(t.get("label", "")) for t in tahuns]
