"""Stage 3A: Thorough local scan of all 35 downloaded BPS PDFs using whitespace-normalized
matching + coordinate-sorted table extraction, plus static CSV summary for Kab & Kota Pasuruan.
"""

from __future__ import annotations

import re
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
PDF_DIR = ROOT / "data" / "raw" / "bps" / "pdfs"
OUT_DIR = ROOT / "data" / "interim" / "bps_pdfs_parsed"
OUT_DIR.mkdir(parents=True, exist_ok=True)

STRONG_PATTERNS = [
    r"pasar\s+dengan\s+bangunan",
    r"pasar\s+permanen",
    r"pasar\s+semi\s+permanen",
    r"pasar\s+tanpa\s+bangunan",
    r"pasar\s+tradisional",
    r"pasar\s+rakyat",
    r"pasar\s+umum",
    r"minimarket",
    r"mini\s+market",
    r"swalayan",
    r"kelompok\s+pertokoan",
    r"lokasi\s+pasar",
    r"pedagang\s+pasar",
    r"pedagang\s+menurut",
    r"kios\s+dan\s+los",
    r"los\s*,?\s*kios",
    r"sarana\s+perdagangan",
    r"sarana\s+ekonomi",
    r"retribusi\s+pasar",
    r"toko\s*/?\s*warung\s+kelontong",
    r"perdagangan\s+dan\s+akomodasi",
]
COMPILED = re.compile("|".join(STRONG_PATTERNS), re.IGNORECASE)


def extract_page_layout(page: pymupdf.Page) -> str:
    """Extract text preserving rows by grouping words/spans by vertical y coordinate."""
    blocks = page.get_text("words")  # (x0, y0, x1, y1, word, block, line, word_no)
    if not blocks:
        return page.get_text("text")
    # Group words into rows by y0 (tolerance 3.5 pts)
    blocks.sort(key=lambda w: (round(w[1] / 4.0), w[0]))
    rows: list[list[tuple]] = []
    for w in blocks:
        if not rows or abs(w[1] - rows[-1][0][1]) > 4.5:
            rows.append([w])
        else:
            rows[-1].append(w)
    lines = []
    for r in rows:
        r.sort(key=lambda w: w[0])
        line = ""
        prev_x1 = None
        for w in r:
            if prev_x1 is not None:
                gap = w[0] - prev_x1
                if gap > 14:
                    line += "  |  "
                elif gap > 2:
                    line += " "
            line += w[4]
            prev_x1 = w[2]
        lines.append(line)
    return "\n".join(lines)


def main() -> None:
    pdfs = sorted(PDF_DIR.glob("*.pdf"))
    index_lines = []
    for pdf_path in pdfs:
        doc = pymupdf.open(pdf_path)
        matched_pages = []
        for i, page in enumerate(doc):
            raw_txt = page.get_text("text")
            norm = re.sub(r"\s+", " ", raw_txt).lower()
            # Skip table of contents (dots/ellipsis heavy)
            if norm.count("....") >= 3 or norm.count("\ufffd\ufffd\ufffd") >= 2:
                continue
            if COMPILED.search(norm) and len(re.findall(r"\b\d+\b", norm)) >= 6:
                # For provincial docs (3500), keep pages that mention pasuruan
                if pdf_path.name.startswith("3500_") and ("pasuruan" not in norm):
                    continue
                layout_txt = extract_page_layout(page)
                first_title_lines = [ln for ln in layout_txt.splitlines()[:10] if ln.strip()]
                header_preview = " // ".join(first_title_lines[:4])[:180]
                matched_pages.append((i + 1, header_preview, layout_txt))
        doc.close()

        index_lines.append(f"\n=== {pdf_path.name} ({len(matched_pages)} data pages) ===")
        for pg, prev, _ in matched_pages:
            index_lines.append(f"  p.{pg:>3}: {prev}")

        if matched_pages:
            out_file = OUT_DIR / f"{pdf_path.stem}.txt"
            with open(out_file, "w", encoding="utf-8") as f:
                for pg, _prev, ltxt in matched_pages:
                    f.write(f"================ PAGE {pg} ================\n")
                    f.write(ltxt)
                    f.write("\n\n")

    (OUT_DIR / "_INDEX_ALL_MARKET_TABLES.txt").write_text("\n".join(index_lines), encoding="utf-8")
    print(f"Scanned {len(pdfs)} PDFs. Index written ({len(index_lines)} lines).")
    print("\n".join(index_lines))


if __name__ == "__main__":
    main()
