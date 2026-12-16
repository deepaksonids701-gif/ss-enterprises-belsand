"""Inventory & Catalog Automation Helper for SS Enterprises Belsand.

Reads the inventory CSV (Master SKU, Item Name, Category, Stock Qty, Cost Price,
MRP, Selling Price, HSN Code, GST %), validates rows, detects low-stock items
against the buffer threshold (default 2), and writes summary reports into
06_reports/.
"""

import argparse
import csv
import json
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = BASE_DIR / "config" / "business_profile.json"
DEMO_INVENTORY = BASE_DIR / "01_inventory" / "inventory_catalog_demo.csv"
DEFAULT_INVENTORY = DEMO_INVENTORY if DEMO_INVENTORY.exists() else (BASE_DIR / "01_inventory" / "inventory_catalog_template.csv")
REPORTS_DIR = BASE_DIR / "06_reports"

REQUIRED_COLUMNS = [
    "Master SKU",
    "Item Name",
    "Category",
    "Stock Qty",
    "Cost Price",
    "MRP",
    "Selling Price",
    "HSN Code",
    "GST %",
]


def load_config(config_path: Path) -> dict:
    """Load central business configuration JSON if present."""
    if not config_path.exists():
        return {}
    return json.loads(config_path.read_text(encoding="utf-8"))


def parse_int(value: str) -> int | None:
    """Parse an integer cell safely, returning None when blank or non-numeric."""
    cleaned = (value or "").strip()
    if not cleaned:
        return None
    try:
        return int(float(cleaned))
    except ValueError:
        return None


def analyze_inventory(csv_path: Path, reorder_threshold: int) -> dict:
    """Inspect inventory rows for completeness and low-stock alerts."""
    if not csv_path.exists():
        raise FileNotFoundError(f"Inventory file not found: {csv_path}")

    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        missing_headers = [col for col in REQUIRED_COLUMNS if col not in headers]
        rows = list(reader)

    low_stock: list[dict] = []
    incomplete_rows: list[dict] = []
    category_counts: dict[str, int] = {}
    populated_items = 0

    for idx, row in enumerate(rows, start=2):
        category = (row.get("Category") or "").strip() or "Uncategorized"
        category_counts[category] = category_counts.get(category, 0) + 1

        sku = (row.get("Master SKU") or "").strip()
        name = (row.get("Item Name") or "").strip()
        qty = parse_int(row.get("Stock Qty") or "")

        missing_fields = [col for col in REQUIRED_COLUMNS if not (row.get(col) or "").strip()]
        if missing_fields:
            incomplete_rows.append({"row": idx, "category": category, "missing": missing_fields})

        if sku or name:
            populated_items += 1
            if qty is not None and qty <= reorder_threshold:
                low_stock.append(
                    {
                        "row": idx,
                        "sku": sku or "(no SKU)",
                        "item_name": name or "(unnamed)",
                        "category": category,
                        "stock_qty": qty,
                    }
                )

    return {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "source_csv": str(csv_path),
        "reorder_threshold": reorder_threshold,
        "missing_headers": missing_headers,
        "total_rows": len(rows),
        "populated_items": populated_items,
        "category_counts": category_counts,
        "low_stock": low_stock,
        "incomplete_rows": incomplete_rows,
    }


def write_markdown_report(summary: dict, output_path: Path) -> None:
    """Write a human-readable inventory health report."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Inventory & Reorder Report — SS Enterprises Belsand",
        "",
        f"- **Generated:** {summary['generated_at']}",
        f"- **Source CSV:** `{summary['source_csv']}`",
        f"- **Reorder Buffer Threshold:** `<= {summary['reorder_threshold']}` pcs",
        f"- **Populated Products:** {summary['populated_items']} / {summary['total_rows']} rows",
        "",
        "## Category Breakdown",
    ]
    for cat, count in summary["category_counts"].items():
        lines.append(f"- **{cat}:** {count} row(s)")

    lines.extend(["", "## Low Stock Alerts"])
    if summary["low_stock"]:
        for item in summary["low_stock"]:
            lines.append(
                f"- Row {item['row']}: `{item['sku']}` — {item['item_name']} "
                f"({item['category']}) -> **{item['stock_qty']}** left"
            )
    else:
        lines.append("- None (or no populated items with numeric Stock Qty yet).")

    lines.extend(["", "## Incomplete Rows (Missing Fields)"])
    if summary["incomplete_rows"]:
        for entry in summary["incomplete_rows"]:
            missing = ", ".join(entry["missing"])
            lines.append(f"- Row {entry['row']} ({entry['category']}): missing `{missing}`")
    else:
        lines.append("- All rows are complete.")

    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="SS Enterprises inventory health check")
    parser.add_argument("--csv", type=Path, default=DEFAULT_INVENTORY, help="Path to inventory CSV")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help="Path to business_profile.json")
    parser.add_argument("--threshold", type=int, default=None, help="Override reorder buffer quantity")
    args = parser.parse_args()

    config = load_config(args.config)
    threshold = args.threshold
    if threshold is None:
        threshold = int(config.get("inventory_rules", {}).get("reorder_buffer_max", 2))

    summary = analyze_inventory(args.csv, threshold)
    report_path = REPORTS_DIR / "inventory_status_report.md"
    write_markdown_report(summary, report_path)
    print(f"Report written to: {report_path}")
    print(
        f"Populated items: {summary['populated_items']}/{summary['total_rows']} | "
        f"Low stock: {len(summary['low_stock'])} | Incomplete rows: {len(summary['incomplete_rows'])}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
