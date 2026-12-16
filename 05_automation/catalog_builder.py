"""Catalog Builder for SS Enterprises Belsand.

Reads 01_inventory/catalog_details.csv (and config/business_profile.json) and
generates:
1. 06_reports/whatsapp_catalog_ready.md  (copy-paste WhatsApp Catalog entries)
2. 01_inventory/catalog_showcase.html    (free static digital storefront catalog)
"""

import csv
import html
import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
CATALOG_CSV = BASE_DIR / "01_inventory" / "catalog_details.csv"
CONFIG_JSON = BASE_DIR / "config" / "business_profile.json"
WHATSAPP_MD = BASE_DIR / "06_reports" / "whatsapp_catalog_ready.md"
SHOWCASE_HTML = BASE_DIR / "01_inventory" / "catalog_showcase.html"


def load_rows(csv_path: Path) -> list[dict]:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def load_profile(config_path: Path) -> dict:
    if not config_path.exists():
        return {}
    return json.loads(config_path.read_text(encoding="utf-8"))


def build_whatsapp_markdown(rows: list[dict], profile: dict) -> str:
    """Group catalog rows by WhatsApp Collection for fast copy-paste upload."""
    collections: dict[str, list[dict]] = {}
    for row in rows:
        col = (row.get("WhatsApp Collection") or "General").strip()
        collections.setdefault(col, []).append(row)

    address = profile.get("location", {}).get("full_address", "Belsand, Sitamarhi - 843316")
    justdial = profile.get("online_listings", {}).get("justdial_shortlink", "")

    lines = [
        "# WhatsApp Business Catalog — Ready-to-Upload Entries",
        "",
        f"- **Business:** {profile.get('business_name', 'SS Enterprises Belsand')}",
        f"- **Address:** {address}",
        f"- **Justdial:** {justdial}" if justdial else "",
        f"- **Total Products:** {len(rows)}",
        "",
        "> Note: Items marked `DEMO` currently show `Price: Ask on WhatsApp` until real prices are filled in `catalog_details.csv`.",
        "",
    ]
    lines = [line for line in lines if line != ""]

    for col_name, items in collections.items():
        lines.extend(["", f"## {col_name} ({len(items)} items)", ""])
        for item in items:
            price = (item.get("Selling Price") or "").strip()
            price_label = f"Rs. {price}" if price and price != "0" else "Blank (Enter Dealer Rate)"
            install = "Installation Available" if (item.get("Installation Available") or "").lower() == "yes" else "Local Delivery Available"
            img_rel = (item.get("Image") or "").strip()
            gal_count = len([g for g in (item.get("Gallery") or "").split("|") if g.strip()])
            photo_label = f"04_website_and_seo/storefront/{img_rel} ({gal_count} photo(s))" if img_rel else "Upload custom photo"
            lines.append(
                f"- **{item['Item Name']}** (`{item['Master SKU']}` | Brand: {item['Brand']})\n"
                f"  - **Price:** {price_label}\n"
                f"  - **Photo:** `{photo_label}`\n"
                f"  - **Description:** {item['Customer Description']} ({install}; Brand Warranty; Prepaid UPI / Online Payment)"
            )

    return "\n".join(lines) + "\n"


def build_showcase_html(rows: list[dict], profile: dict) -> str:
    """Generate a free, zero-dependency static HTML digital catalog page."""
    shop_name = html.escape(profile.get("business_name", "SS Enterprises Belsand"))
    address = html.escape(profile.get("location", {}).get("full_address", "Belsand, Sitamarhi - 843316"))
    justdial = html.escape(profile.get("online_listings", {}).get("justdial_shortlink", ""))

    # Embed safe JSON for client-side filtering/search
    items_json = json.dumps(rows, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{shop_name} — Digital Product Catalog</title>
  <style>
    :root {{
      --bg: #f8fafc; --card: #ffffff; --border: #e2e8f0;
      --text: #0f172a; --muted: #475569; --accent: #0284c7; --badge: #e0f2fe;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: system-ui, -apple-system, Segoe UI, sans-serif; background: var(--bg); color: var(--text); padding: 20px 14px 48px; }}
    .wrap {{ max-width: 1080px; margin: 0 auto; }}
    header {{ background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 18px 20px; margin-bottom: 16px; }}
    h1 {{ margin: 0 0 6px; font-size: 1.45rem; }}
    .meta {{ color: var(--muted); font-size: 0.9rem; margin: 0; }}
    .toolbar {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 16px; }}
    input, select {{ padding: 9px 12px; border: 1px solid var(--border); border-radius: 8px; background: var(--card); font-size: 0.9rem; }}
    input {{ flex: 1; min-width: 220px; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 14px; }}
    .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 15px; display: flex; flex-direction: column; gap: 8px; }}
    .top {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; font-size: 0.78rem; color: var(--muted); }}
    .badge {{ background: var(--badge); color: var(--accent); padding: 2px 8px; border-radius: 999px; font-weight: 600; }}
    .title {{ font-weight: 700; font-size: 1rem; margin: 0; }}
    .desc {{ font-size: 0.87rem; color: var(--muted); margin: 0; flex: 1; }}
    .foot {{ display: flex; justify-content: space-between; align-items: center; padding-top: 8px; border-top: 1px solid var(--border); font-size: 0.82rem; }}
    .price {{ font-weight: 700; color: #15803d; }}
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <h1>{shop_name} — Product Catalog</h1>
      <p class="meta">{address}{(" | Justdial: " + justdial) if justdial else ""}</p>
    </header>
    <div class="toolbar">
      <input id="searchBox" type="search" placeholder="Search product, SKU, or brand (e.g. CP Plus, Okaya, Exide, Luminous, Dish TV)..." />
      <select id="catFilter"><option value="">All Categories</option></select>
      <select id="brandFilter"><option value="">All Brands</option></select>
    </div>
    <div id="countLabel" class="meta" style="margin-bottom: 10px;"></div>
    <div id="grid" class="grid"></div>
  </div>
  <script>
    const ITEMS = {items_json};
    const catSelect = document.getElementById("catFilter");
    const brandSelect = document.getElementById("brandFilter");
    const searchBox = document.getElementById("searchBox");
    const grid = document.getElementById("grid");
    const countLabel = document.getElementById("countLabel");

    [...new Set(ITEMS.map(i => i.Category))].forEach(c => {{
      const o = document.createElement("option"); o.value = c; o.textContent = c; catSelect.appendChild(o);
    }});
    [...new Set(ITEMS.map(i => i.Brand))].forEach(b => {{
      const o = document.createElement("option"); o.value = b; o.textContent = b; brandSelect.appendChild(o);
    }});

    function render() {{
      const q = searchBox.value.trim().toLowerCase();
      const cat = catSelect.value;
      const brand = brandSelect.value;
      const filtered = ITEMS.filter(i =>
        (!cat || i.Category === cat) &&
        (!brand || i.Brand === brand) &&
        (!q || (i["Item Name"] + " " + i.Brand + " " + i["Master SKU"] + " " + i["Customer Description"]).toLowerCase().includes(q))
      );
      countLabel.textContent = `Showing ${{filtered.length}} of ${{ITEMS.length}} products`;
      grid.innerHTML = filtered.map(i => {{
        const p = i["Selling Price"] && i["Selling Price"] !== "0" ? `Rs. ${{i["Selling Price"]}}` : "Best Rate (Ask / COD)";
        return `<article class="card">
          <div class="top"><span>${{i["Master SKU"]}}</span><span class="badge">${{i.Brand}}</span></div>
          <h2 class="title">${{i["Item Name"]}}</h2>
          <p class="desc">${{i["Customer Description"]}}</p>
          <div class="foot"><span class="price">${{p}}</span><span>${{i["Data Mode"] || ""}}</span></div>
        </article>`;
      }}).join("");
    }}

    searchBox.addEventListener("input", render);
    catSelect.addEventListener("change", render);
    brandSelect.addEventListener("change", render);
    render();
  </script>
</body>
</html>
"""


def main() -> int:
    rows = load_rows(CATALOG_CSV)
    profile = load_profile(CONFIG_JSON)

    WHATSAPP_MD.parent.mkdir(parents=True, exist_ok=True)
    WHATSAPP_MD.write_text(build_whatsapp_markdown(rows, profile), encoding="utf-8")
    SHOWCASE_HTML.write_text(build_showcase_html(rows, profile), encoding="utf-8")

    print(f"Built WhatsApp catalog markdown: {WHATSAPP_MD}")
    print(f"Built static catalog showcase: {SHOWCASE_HTML}")
    print(f"Total catalog items processed: {len(rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
