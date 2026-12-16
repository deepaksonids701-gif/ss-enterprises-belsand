"""Setup Readiness & Automation Audit for SS Enterprises Belsand.

Checks central config placeholders, verifies required workspace folders/files,
runs the inventory health check, and prints a concise readiness summary.
"""

import json
import re
from pathlib import Path

from inventory_manager import analyze_inventory, load_config, write_markdown_report


BASE_DIR = Path(__file__).resolve().parent.parent
PLACEHOLDER_RE = re.compile(r"\[FILL:[^\]]+\]")


def find_placeholders(paths: list[Path]) -> dict[str, list[str]]:
    """Scan config and template files for unfilled [FILL: ...] markers."""
    findings: dict[str, list[str]] = {}
    for path in paths:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        matches = sorted(set(PLACEHOLDER_RE.findall(text)))
        if matches:
            findings[str(path.relative_to(BASE_DIR))] = matches
    return findings


def main() -> int:
    config_path = BASE_DIR / "config" / "business_profile.json"
    demo_inventory = BASE_DIR / "01_inventory" / "inventory_catalog_demo.csv"
    inventory_path = demo_inventory if demo_inventory.exists() else (BASE_DIR / "01_inventory" / "inventory_catalog_template.csv")
    report_path = BASE_DIR / "06_reports" / "inventory_status_report.md"

    config = load_config(config_path)
    threshold = int(config.get("inventory_rules", {}).get("reorder_buffer_max", 2))
    inv_summary = analyze_inventory(inventory_path, threshold)
    write_markdown_report(inv_summary, report_path)

    scan_targets = [
        config_path,
        BASE_DIR / "02_whatsapp" / "catalog_collections.md",
        BASE_DIR / "02_whatsapp" / "quick_replies_and_crm.md",
        BASE_DIR / "03_ads_and_creatives" / "ai_creative_workflow.md",
    ]
    pending_placeholders = find_placeholders(scan_targets)

    audit = {
        "business_name": config.get("business_name", "SS Enterprises Belsand"),
        "populated_products": inv_summary["populated_items"],
        "incomplete_inventory_rows": len(inv_summary["incomplete_rows"]),
        "low_stock_alerts": len(inv_summary["low_stock"]),
        "pending_placeholders": pending_placeholders,
    }
    audit_path = BASE_DIR / "06_reports" / "setup_audit.json"
    audit_path.parent.mkdir(parents=True, exist_ok=True)
    audit_path.write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Setup audit saved: {audit_path}")
    print(f"Pending placeholder files: {len(pending_placeholders)}")
    print(
        f"Inventory: {inv_summary['populated_items']} populated | "
        f"{len(inv_summary['low_stock'])} low-stock | "
        f"{len(inv_summary['incomplete_rows'])} incomplete rows"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
