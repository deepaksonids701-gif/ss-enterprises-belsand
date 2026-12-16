"""Daily & Monthly Operations Summary Script for SS Enterprises Belsand.

Reads 07_operations/daily_sales_and_service_log.csv and
07_operations/customer_crm_tracker.csv and writes 06_reports/operations_report.md.
"""

import csv
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
SALES_CSV = BASE_DIR / "07_operations" / "daily_sales_and_service_log.csv"
CRM_CSV = BASE_DIR / "07_operations" / "customer_crm_tracker.csv"
REPORT_MD = BASE_DIR / "06_reports" / "operations_report.md"


def read_csv_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return [r for r in csv.DictReader(handle) if any((v or "").strip() for v in r.values())]


def main() -> int:
    sales_rows = read_csv_rows(SALES_CSV)
    crm_rows = read_csv_rows(CRM_CSV)

    status_counts: dict[str, int] = {}
    payment_totals: dict[str, float] = {}
    pending_followups = 0

    for row in sales_rows:
        status = (row.get("Status") or "Unspecified").strip()
        status_counts[status] = status_counts.get(status, 0) + 1

        mode = (row.get("Payment Mode") or "Unspecified").strip()
        try:
            amt = float((row.get("Amount (INR)") or "0").strip() or 0)
        except ValueError:
            amt = 0.0
        payment_totals[mode] = payment_totals.get(mode, 0.0) + amt

        if (row.get("Follow-up Done") or "").strip().lower() not in {"yes", "y", "true", "done"}:
            pending_followups += 1

    saved_broadcast = sum(
        1 for r in crm_rows if (r.get("Broadcast List Saved") or "").strip().lower() in {"yes", "y", "true"}
    )

    lines = [
        "# Operations Summary Report — SS Enterprises Belsand",
        "",
        f"- **Generated:** {datetime.now().isoformat(timespec='seconds')}",
        f"- **Logged Orders / Services:** {len(sales_rows)}",
        f"- **Pending Customer Follow-ups:** {pending_followups}",
        f"- **CRM Customers Tracked:** {len(crm_rows)} (Broadcast Saved: {saved_broadcast})",
        "",
        "## Order & Service Status Breakdown",
    ]
    if status_counts:
        for k, v in status_counts.items():
            lines.append(f"- **{k}:** {v}")
    else:
        lines.append("- No orders logged yet.")

    lines.extend(["", "## Payment Totals (INR)"])
    if payment_totals:
        for mode, total in payment_totals.items():
            lines.append(f"- **{mode}:** {total:.2f}")
    else:
        lines.append("- No payments logged yet.")

    REPORT_MD.parent.mkdir(parents=True, exist_ok=True)
    REPORT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Operations report written: {REPORT_MD}")
    print(f"Orders: {len(sales_rows)} | CRM customers: {len(crm_rows)} | Pending follow-ups: {pending_followups}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
