"""Pricing & Discount Calculator for SS Enterprises Belsand.

Reads 01_inventory/catalog_details.csv, recalculates Selling Price from MRP and
Discount %, optionally applies a bulk category/global discount override, and
writes 06_reports/pricing_summary.md with margin diagnostics.
"""

import argparse
import csv
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
CATALOG_CSV = BASE_DIR / "01_inventory" / "catalog_details.csv"
REPORT_MD = BASE_DIR / "06_reports" / "pricing_summary.md"


def to_float(val: str) -> float:
    try:
        return float((val or "").strip() or 0)
    except ValueError:
        return 0.0


def main() -> int:
    parser = argparse.ArgumentParser(description="Recalculate Selling Price from MRP and Discount percent")
    parser.add_argument("--csv", type=Path, default=CATALOG_CSV, help="Path to catalog_details.csv")
    parser.add_argument("--discount", type=float, default=None, help="Optional override discount percentage")
    parser.add_argument("--category", type=str, default=None, help="Apply override only to this category")
    args = parser.parse_args()

    with args.csv.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)

    low_margin: list[str] = []
    for idx, row in enumerate(rows, start=2):
        if None in row:
            raise ValueError(f"Row {idx} has extra unquoted commas: {row[None]}")
        mrp = to_float(row.get("MRP", ""))
        cost = to_float(row.get("Cost Price", ""))
        disc = to_float(row.get("Discount %", ""))

        if args.discount is not None and (args.category is None or row.get("Category") == args.category):
            disc = args.discount
            row["Discount %"] = f"{disc:g}"

        if mrp > 0:
            selling = round(mrp * (1.0 - disc / 100.0))
            row["Selling Price"] = str(selling)
        else:
            selling = to_float(row.get("Selling Price", ""))

        if selling > 0 and cost > 0 and selling <= cost:
            low_margin.append(f"{row.get('Master SKU')} ({row.get('Item Name')}): Cost {cost:g} >= Selling {selling:g}")

    with args.csv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    lines = [
        "# Pricing & Discount Summary — SS Enterprises Belsand",
        "",
        f"- **Generated:** {datetime.now().isoformat(timespec='seconds')}",
        f"- **Catalog Rows:** {len(rows)}",
        f"- **Margin Alerts (Selling <= Cost):** {len(low_margin)}",
        "",
        "| SKU | Item Name | Cost | MRP | Disc % | Selling | Profit | Mode |",
        "| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |",
    ]
    for row in rows:
        cost = to_float(row.get("Cost Price", ""))
        mrp = to_float(row.get("MRP", ""))
        disc = to_float(row.get("Discount %", ""))
        selling = to_float(row.get("Selling Price", ""))
        profit = selling - cost
        lines.append(
            f"| {row.get('Master SKU')} | {row.get('Item Name')} | {cost:g} | {mrp:g} | {disc:g}% | {selling:g} | {profit:g} | {row.get('Data Mode')} |"
        )

    if low_margin:
        lines.extend(["", "## Margin Alerts"] + [f"- {m}" for m in low_margin])

    REPORT_MD.parent.mkdir(parents=True, exist_ok=True)
    REPORT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Updated pricing in {args.csv} and wrote {REPORT_MD} ({len(rows)} items, {len(low_margin)} margin alerts)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
