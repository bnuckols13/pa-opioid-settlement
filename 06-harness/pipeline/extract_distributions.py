#!/usr/bin/env python3
"""Task 2 - Flatten the Trust's annual distribution spreadsheets to
distributions.csv (recipient -> grand-total payment -> year).

Each workbook is parsed EXPLICITLY (named sheet + grand-total column) rather than
heuristically, so we capture each county/litigant's headline payment exactly once.
"""
import csv, os, urllib.request, datetime
import openpyxl

ROOT = os.path.join(os.path.dirname(__file__), "..")
RAW = os.path.join(ROOT, "raw")
os.makedirs(RAW, exist_ok=True)
RETRIEVED = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

# (label, year, url, sheet, header_row_idx, name_col_idx, grand_total_header)
SPECS = [
    ("Payment 3", "2023",
     "https://www.paopioidtrust.org/getmedia/d6e77bd2-4019-4619-ab01-b7167fcf33dd/Trust-Payment-3-Revised.xlsx",
     "Payment 3 Breakdown", 0, 0, "Total Payment 3"),
    ("Payment 4", "2024",
     "https://www.paopioidtrust.org/getmedia/62a2fe40-fbf2-4d4e-b6ef-2c10a01b5275/Trust-Payment-4-Revised.xlsx",
     "Summary", 2, 0, "GRAND TOTAL"),
    ("Payment 5", "2025",
     "https://www.paopioidtrust.org/getmedia/258ecc86-e412-4d9f-8be3-5570be4d5496/Trust-Payment-5.xlsx",
     "Summary", 3, 2, "GRAND TOTAL"),
]

def download(url, year):
    fn = os.path.join(RAW, f"dist_{year}.xlsx")
    if not os.path.exists(fn):
        req = urllib.request.Request(url, headers={"User-Agent": "checkbook/1.0"})
        with urllib.request.urlopen(req, timeout=120) as r, open(fn, "wb") as f:
            f.write(r.read())
    return fn

rows = []
for label, year, url, sheet, hdr_idx, name_col, total_hdr in SPECS:
    fn = download(url, year)
    wb = openpyxl.load_workbook(fn, data_only=True)
    ws = wb[sheet]
    grid = list(ws.iter_rows(values_only=True))
    header = [str(c).strip() if c is not None else "" for c in grid[hdr_idx]]
    try:
        amt_col = header.index(total_hdr)
    except ValueError:
        # tolerate trailing spaces / case
        amt_col = next(j for j, h in enumerate(header)
                       if h.strip().lower() == total_hdr.lower())
    year_total = 0.0
    for row in grid[hdr_idx + 1:]:
        if not row or name_col >= len(row):
            continue
        name = row[name_col]
        if name in (None, ""):
            continue
        name = str(name).strip()
        if name.lower() in ("total", "totals", "grand total", "statewide", "state"):
            continue
        val = row[amt_col] if amt_col < len(row) else None
        if not isinstance(val, (int, float)):
            continue
        amount = round(float(val), 2)
        year_total += amount
        rows.append({
            "year": year, "payment": label, "recipient": name,
            "grand_total": amount, "source_url": url, "retrieved_at": RETRIEVED,
        })
    print(f"{year} {label}: {sum(1 for r in rows if r['year']==year)} recipients, "
          f"sheet total ${year_total:,.2f}")

out = os.path.join(ROOT, "distributions.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["year", "payment", "recipient",
                                      "grand_total", "source_url", "retrieved_at"])
    w.writeheader()
    w.writerows(rows)
print(f"wrote {out} ({len(rows)} rows)")
