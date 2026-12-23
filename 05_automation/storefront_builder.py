"""Free Storefront Website Builder for SS Enterprises Belsand.

Reads 01_inventory/catalog_details.csv and config/business_profile.json
and generates a zero-dependency, mobile-friendly static storefront website at:
04_website_and_seo/storefront/index.html
"""

import csv
import html
import json
import re
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
CATALOG_CSV = BASE_DIR / "01_inventory" / "catalog_details.csv"
CONFIG_JSON = BASE_DIR / "config" / "business_profile.json"
OUT_HTML = BASE_DIR / "04_website_and_seo" / "storefront" / "index.html"
IMAGES_DIR = OUT_HTML.parent / "images"


def resolve_product_image(row: dict) -> str:
    """Prefer per-SKU photo in images/<SKU>.(jpg|jpeg|png|webp) if present, else CSV Image."""
    sku = (row.get("Master SKU") or "").strip()
    if sku and IMAGES_DIR.exists():
        for ext in (".jpg", ".jpeg", ".png", ".webp"):
            candidate = IMAGES_DIR / f"{sku}{ext}"
            if candidate.exists():
                return f"images/{candidate.name}"
    return (row.get("Image") or "").strip()


def load_rows(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        row["Image"] = resolve_product_image(row)
    return rows


def load_profile(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def clean_wa_number(raw: str) -> str:
    digits = re.sub(r"\D", "", raw or "")
    if "[FILL" in (raw or "") or len(digits) < 10:
        return ""
    if len(digits) == 10:
        return "91" + digits
    return digits


def build_storefront_html(rows: list[dict], profile: dict) -> str:
    shop_name = html.escape(profile.get("business_name", "SS Enterprises Belsand"))
    loc = profile.get("location", {})
    address = html.escape(loc.get("full_address", "Belsand, Sitamarhi - 843316, Bihar"))
    areas = html.escape(", ".join(loc.get("target_areas", ["Belsand", "Sitamarhi"])))
    justdial = html.escape(profile.get("online_listings", {}).get("justdial_shortlink", ""))
    maps_url = html.escape((loc.get("google_maps_url") or "").strip())
    gbp_raw = (profile.get("online_listings", {}).get("google_business_profile") or "").strip()
    google_shop_url = html.escape(gbp_raw if (gbp_raw and "[FILL" not in gbp_raw) else (loc.get("google_maps_url") or "").strip())
    site_verif = html.escape((profile.get("online_listings", {}).get("google_site_verification") or "").strip())
    wa_raw = (profile.get("contact", {}).get("whatsapp_number") or "").strip()
    wa_display = html.escape(wa_raw) if wa_raw and "[FILL" not in wa_raw else ""
    wa_digits = clean_wa_number(wa_raw)
    hours_raw = (profile.get("contact", {}).get("business_hours") or "").strip()
    hours_display = html.escape(hours_raw) if hours_raw and "[FILL" not in hours_raw else ""
    gstin_raw = (profile.get("tax_and_payments", {}).get("gstin") or "").strip()
    gstin = html.escape(gstin_raw) if gstin_raw and "[FILL" not in gstin_raw else ""
    upi_raw = (profile.get("tax_and_payments", {}).get("upi_id") or "").strip()
    upi_id = html.escape(upi_raw) if upi_raw and "[FILL" not in upi_raw else ""
    upi_qr = html.escape((profile.get("tax_and_payments", {}).get("upi_qr_image") or "").strip())

    items_json = json.dumps(rows, ensure_ascii=False)
    site_url = (profile.get("contact", {}).get("website_url") or "https://deepaksonids701-gif.github.io/ss-enterprises-belsand/").strip().rstrip("/") + "/"
    coords = loc.get("coordinates", {})
    product_list_elements = []
    for pos, r in enumerate([x for x in rows if str(x.get("Selling Price") or "").strip().isdigit() and int(x.get("Selling Price") or 0) > 0], start=1):
        sku_val = str(r.get("Master SKU") or "").strip()
        img_rel = str(r.get("Image") or "").strip()
        img_abs = img_rel if img_rel.startswith("http") else (site_url + img_rel.lstrip("/") if img_rel else "")
        stock_ok = int(float(r.get("Stock Qty") or 0)) > 0
        product_obj = {
            "@type": "Product",
            "name": str(r.get("Item Name") or sku_val),
            "sku": sku_val,
            "category": str(r.get("Category") or "Electronics"),
            "description": str(r.get("Customer Description") or ""),
            "brand": {"@type": "Brand", "name": str(r.get("Brand") or "SS Enterprises")},
            "offers": {
                "@type": "Offer",
                "url": f"{site_url}?sku={sku_val}",
                "priceCurrency": "INR",
                "price": str(int(float(r.get("Selling Price") or 0))),
                "availability": "https://schema.org/InStock" if stock_ok else "https://schema.org/OutOfStock",
                "itemCondition": "https://schema.org/NewCondition",
            },
        }
        if img_abs:
            product_obj["image"] = img_abs
        product_list_elements.append({"@type": "ListItem", "position": pos, "item": product_obj})

    structured_data_obj = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "ElectronicsStore",
                "name": profile.get("business_name", "SS Enterprises Belsand"),
                "url": site_url,
                "telephone": wa_raw if (wa_raw and "[FILL" not in wa_raw) else "+919931084367",
                "email": (profile.get("contact", {}).get("email") or "").strip(),
                "priceRange": "₹₹",
                "address": {
                    "@type": "PostalAddress",
                    "streetAddress": loc.get("full_address", "07, Nagarpanchayat Belsand"),
                    "addressLocality": loc.get("town", "Belsand"),
                    "addressRegion": loc.get("state", "Bihar"),
                    "postalCode": str(loc.get("pin_code", "843316")),
                    "addressCountry": "IN",
                },
                "geo": {
                    "@type": "GeoCoordinates",
                    "latitude": coords.get("lat", 26.4428061),
                    "longitude": coords.get("lng", 85.4011794),
                },
                "openingHours": "Mo-Su 08:00-20:00",
                "areaServed": loc.get("target_areas", ["Belsand", "Sitamarhi"]),
                "sameAs": [u for u in [loc.get("google_maps_url"), profile.get("online_listings", {}).get("justdial_shortlink")] if u],
            },
            {
                "@type": "ItemList",
                "name": f"{profile.get('business_name', 'SS Enterprises Belsand')} Catalog",
                "numberOfItems": len(product_list_elements),
                "itemListElement": product_list_elements,
            },
        ],
    }
    structured_data_json = json.dumps(structured_data_obj, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="theme-color" content="#0f172a" />
  <link rel="icon" type="image/x-icon" href="./favicon.ico" />
  <link rel="icon" type="image/png" sizes="192x192" href="./icon-192.png" />
  <link rel="apple-touch-icon" href="./icon-192.png" />
  <link rel="manifest" href="./manifest.webmanifest" />
  {f'<meta name="google-site-verification" content="{site_verif}" />' if site_verif else ''}
  <title>{shop_name} — Online Store & Catalog</title>
  <script type="application/ld+json">{structured_data_json}</script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <style>
    :root {{
      --bg: #f1f5f9; --card: #ffffff; --border: #e2e8f0;
      --text: #0f172a; --muted: #475569; --primary: #0284c7; --primary-dark: #0369a1;
      --green: #16a34a; --soft: #e0f2fe;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: 'Plus Jakarta Sans', 'Noto Sans Devanagari', system-ui, -apple-system, Segoe UI, sans-serif; background: var(--bg); color: var(--text); padding-bottom: 112px; }}
    .hero {{ background: linear-gradient(135deg, #090d16 0%, #0f172a 60%, #0c4a6e 100%); color: #fff; padding: 10px clamp(12px, 2.2vw, 28px); border-bottom: 2px solid #38bdf8; position: sticky; top: 0; z-index: 35; box-shadow: 0 4px 16px rgba(15,23,42,0.16); }}
    .wrap {{ width: 100%; max-width: 100%; margin: 0 auto; }}
    .header-bar {{ display: flex; align-items: center; justify-content: space-between; gap: 10px; }}
    .brand-left {{ min-width: 0; display: flex; flex-direction: column; gap: 1px; }}
    .hero h1 {{ margin: 0; font-size: 1.15rem; font-weight: 800; letter-spacing: -0.02em; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .hero-sub {{ margin: 0; color: #94a3b8; font-size: 0.72rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .header-right {{ display: flex; align-items: center; gap: 8px; flex: 0 0 auto; position: relative; }}
    .hdr-icon-btn {{
      display: inline-flex; align-items: center; gap: 6px; background: rgba(255,255,255,0.1);
      color: #fff; border: 1px solid rgba(255,255,255,0.2); border-radius: 999px;
      padding: 6px 11px; font-size: 0.76rem; font-weight: 700; cursor: pointer; white-space: nowrap;
      transition: background 0.16s, border-color 0.16s;
    }}
    .hdr-icon-btn:hover {{ background: rgba(255,255,255,0.18); border-color: rgba(255,255,255,0.4); }}
    .hdr-ai-btn {{ background: rgba(16,185,129,0.2); border-color: rgba(74,222,128,0.45); color: #dcfce7; }}
    .profile-trigger {{
      display: inline-flex; align-items: center; gap: 7px; background: #ffffff; color: #0f172a;
      border: 0; border-radius: 999px; padding: 4px 10px 4px 4px; font-size: 0.76rem; font-weight: 800;
      cursor: pointer; white-space: nowrap; box-shadow: 0 2px 8px rgba(0,0,0,0.2);
    }}
    .avatar-circle {{
      width: 28px; height: 28px; border-radius: 50%; background: #e0f2fe; color: #0369a1;
      display: inline-flex; align-items: center; justify-content: center; overflow: hidden; flex: 0 0 28px;
      font-size: 0.76rem; font-weight: 800;
    }}
    .avatar-circle img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
    .acct-menu {{
      position: absolute; right: 0; top: calc(100% + 8px); width: 292px; max-width: calc(100vw - 20px);
      background: #fff; color: var(--text); border: 1px solid var(--border); border-radius: 14px;
      box-shadow: 0 18px 42px rgba(15,23,42,0.24); padding: 12px; display: none; z-index: 60;
      flex-direction: column; gap: 8px;
    }}
    .acct-menu.open {{ display: flex; }}
    .acct-head {{ display: flex; align-items: center; gap: 10px; padding-bottom: 9px; border-bottom: 1px solid var(--border); }}
    .acct-item {{
      width: 100%; display: flex; align-items: center; justify-content: space-between; gap: 8px;
      background: #f8fafc; color: #0f172a; border: 1px solid var(--border); border-radius: 10px;
      padding: 9px 11px; font-size: 0.8rem; font-weight: 700; cursor: pointer; text-decoration: none; text-align: left;
    }}
    .acct-item:hover {{ background: #f1f5f9; border-color: #94a3b8; }}
    .acct-google-btn {{
      width: 100%; display: inline-flex; align-items: center; justify-content: center; gap: 8px;
      background: #fff; color: #0f172a; border: 1px solid #cbd5e1; border-radius: 10px;
      padding: 9px 12px; font-size: 0.82rem; font-weight: 700; cursor: pointer; box-shadow: 0 1px 3px rgba(15,23,42,0.06);
    }}
    .acct-google-btn:hover {{ background: #f8fafc; border-color: #94a3b8; }}
    .acct-links {{ display: flex; flex-wrap: wrap; gap: 6px; padding-top: 6px; border-top: 1px dashed var(--border); }}
    .acct-chip-link {{
      font-size: 0.72rem; font-weight: 700; color: #0369a1; background: #e0f2fe; border-radius: 999px;
      padding: 4px 9px; text-decoration: none;
    }}
    .cust-profile-card {{
      display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
      padding: 12px; background: linear-gradient(135deg, #eff6ff, #f8fafc); border: 1px solid #bfdbfe;
      border-radius: 12px; margin-bottom: 12px;
    }}
    .main {{ padding: 14px clamp(12px, 2.2vw, 28px); }}
    .banner-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 10px; margin-bottom: 14px; }}
    .banner-grid img {{ width: 100%; height: auto; aspect-ratio: 16 / 7; object-fit: cover; border-radius: 12px; border: 1px solid var(--border); display: block; background: #0f172a; }}
    .catalog-layout {{ display: flex; align-items: flex-start; gap: 14px; margin-top: 4px; }}
    .side-cat-rail {{
      width: 224px; flex: 0 0 224px; background: var(--card); border: 1px solid var(--border);
      border-radius: 14px; padding: 8px; display: flex; flex-direction: column; gap: 5px;
      position: sticky; top: 72px; max-height: calc(100vh - 142px); overflow-y: auto; scrollbar-width: none; -ms-overflow-style: none;
      box-shadow: 0 2px 10px rgba(15,23,42,0.04); z-index: 10;
    }}
    .side-cat-rail::-webkit-scrollbar {{ display: none; }}
    .side-cat-title {{ font-size: 0.72rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); padding: 4px 8px 6px; border-bottom: 1px solid var(--border); margin-bottom: 2px; }}
    .rail-cat-btn {{
      position: relative; width: 100%; background: transparent; border: 1px solid transparent;
      border-radius: 10px; padding: 7px 8px; display: flex; align-items: center; gap: 9px;
      text-align: left; cursor: pointer; color: var(--text); transition: all 0.16s;
    }}
    .rail-cat-btn:hover {{ background: #f8fafc; border-color: var(--border); }}
    .rail-cat-btn.active {{ background: #ecfdf5; border-color: #86efac; color: #14532d; }}
    .rail-cat-btn.active::before {{
      content: ""; position: absolute; left: 0; top: 6px; bottom: 6px; width: 4px;
      border-radius: 0 4px 4px 0; background: #16a34a;
    }}
    .rail-ic {{
      width: 36px; height: 36px; flex: 0 0 36px; border-radius: 9px; background: #f1f5f9;
      border: 1px solid var(--border); display: flex; align-items: center; justify-content: center;
      color: #0f172a;
    }}
    .rail-cat-btn.active .rail-ic {{ background: #dcfce7; border-color: #86efac; color: #15803d; }}
    .rail-txt {{ flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 1px; }}
    .rail-name {{ font-size: 0.8rem; font-weight: 700; line-height: 1.25; word-break: break-word; }}
    .rail-cnt {{ font-size: 0.69rem; color: var(--muted); font-weight: 600; }}
    .catalog-stage {{ flex: 1 1 auto; min-width: 0; width: 100%; }}
    .cat-chips {{ display: flex; flex-wrap: wrap; gap: 7px; margin-bottom: 10px; }}
    .chip {{ padding: 7px 12px; border-radius: 999px; border: 1px solid var(--border); background: var(--card); color: var(--text); font-size: 0.79rem; font-weight: 600; cursor: pointer; transition: all 0.18s; white-space: nowrap; flex: 0 0 auto; }}
    .chip:hover {{ border-color: var(--primary); color: var(--primary-dark); }}
    .chip.active {{ background: #0f172a; color: #fff; border-color: #0f172a; }}
    .controls {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }}
    input, select {{ padding: 10px 12px; border: 1px solid var(--border); border-radius: 10px; background: var(--card); font-size: 0.88rem; min-width: 0; }}
    input[type="search"] {{ flex: 1 1 220px; width: 100%; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(215px, 1fr)); gap: 12px; }}
    .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 13px; padding: 10px; display: flex; flex-direction: column; gap: 6px; box-shadow: 0 2px 10px rgba(15,23,42,0.04); transition: transform 0.2s, box-shadow 0.2s, border-color 0.2s; min-width: 0; }}
    .card:hover {{ transform: translateY(-2px); box-shadow: 0 10px 22px rgba(15,23,42,0.08); border-color: #94a3b8; }}
    .card.sku-focus {{ border: 2px solid #25D366; box-shadow: 0 0 0 4px rgba(37,211,102,0.22); }}
    .thumb-wrap {{ position: relative; width: 100%; aspect-ratio: 4 / 3; background: #fff; border-radius: 10px; overflow: hidden; display: flex; align-items: center; justify-content: center; cursor: pointer; border: 1px solid #e2e8f0; }}
    .thumb-wrap img {{ width: 100%; height: 100%; object-fit: cover; display: block; transition: transform 0.25s; }}
    .card:hover .thumb-wrap img {{ transform: scale(1.03); }}
    .gal-badge {{ position: absolute; bottom: 7px; left: 7px; background: rgba(15,23,42,0.8); color: #fff; font-size: 0.66rem; font-weight: 700; padding: 2px 7px; border-radius: 999px; }}
    .card-add-float {{ position: absolute; bottom: 6px; right: 6px; z-index: 3; background: #fff; color: #16a34a; border: 1.5px solid #16a34a; border-radius: 8px; padding: 4px 11px; font-size: 0.74rem; font-weight: 800; cursor: pointer; box-shadow: 0 3px 8px rgba(15,23,42,0.14); }}
    .card-add-float:hover {{ background: #16a34a; color: #fff; }}
    .card-qty-float {{ position: absolute; bottom: 6px; right: 6px; z-index: 3; background: #16a34a; color: #fff; border-radius: 8px; display: inline-flex; align-items: center; overflow: hidden; box-shadow: 0 3px 8px rgba(22,163,74,0.3); }}
    .card-qty-float button {{ background: transparent; color: #fff; border: 0; padding: 4px 8px; font-weight: 800; font-size: 0.78rem; cursor: pointer; }}
    .card-qty-float span {{ padding: 0 4px; font-size: 0.76rem; font-weight: 800; }}
    .price-row {{ display: flex; align-items: center; flex-wrap: wrap; gap: 5px; margin-top: 2px; }}
    .price-pill {{ background: #15803d; color: #fff; padding: 2px 7px; border-radius: 6px; font-size: 0.84rem; font-weight: 800; white-space: nowrap; }}
    .off-line {{ font-size: 0.72rem; font-weight: 800; color: #16a34a; padding-bottom: 4px; border-bottom: 1px dashed #cbd5e1; }}
    .meta-row {{ display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; font-size: 0.7rem; color: var(--muted); gap: 4px; min-width: 0; }}
    .brand-tag {{ background: var(--soft); color: var(--primary-dark); padding: 2px 7px; border-radius: 999px; font-weight: 600; white-space: nowrap; max-width: 100%; overflow: hidden; text-overflow: ellipsis; }}
    .card h2 {{ margin: 0; font-size: 0.9rem; line-height: 1.3; font-weight: 700; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }}
    .card p {{ margin: 0; font-size: 0.78rem; color: var(--muted); flex: 1; line-height: 1.38; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }}
    .card-rating-bar {{ display: inline-flex; align-items: center; gap: 5px; background: #fffbeb; border: 1px solid #fde68a; color: #92400e; border-radius: 7px; padding: 3px 7px; font-size: 0.71rem; font-weight: 700; cursor: pointer; align-self: flex-start; transition: background 0.15s; max-width: 100%; }}
    .card-rating-bar:hover {{ background: #fef3c7; }}
    .card-rating-bar.unrated {{ background: #f8fafc; border-color: var(--border); color: var(--muted); }}
    .rev-stars {{ color: #f59e0b; letter-spacing: 0.5px; }}
    .rev-stars-meter {{ position: relative; display: inline-block; line-height: 1; font-size: 0.86rem; letter-spacing: 1px; vertical-align: middle; }}
    .rev-stars-base {{ color: #cbd5e1; }}
    .rev-stars-fill {{ position: absolute; left: 0; top: 0; overflow: hidden; white-space: nowrap; color: #f59e0b; }}
    .rev-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 12px; margin-top: 12px; }}
    .rev-card {{ background: #f8fafc; border: 1px solid var(--border); border-radius: 12px; padding: 12px; display: flex; flex-direction: column; gap: 6px; }}
    .rev-badge {{ display: inline-flex; align-items: center; gap: 4px; font-size: 0.69rem; font-weight: 700; padding: 2px 8px; border-radius: 999px; width: fit-content; }}
    .rev-badge.delivery {{ background: #dcfce7; color: #166534; border: 1px solid #86efac; }}
    .rev-badge.shop {{ background: #e0f2fe; color: #0369a1; border: 1px solid #bae6fd; }}
    .star-picker {{ display: inline-flex; gap: 6px; margin: 6px 0; }}
    .star-btn {{ width: 36px; height: 36px; border-radius: 9px; border: 1px solid var(--border); background: #f8fafc; color: #94a3b8; font-size: 1.25rem; cursor: pointer; display: inline-flex; align-items: center; justify-content: center; }}
    .star-btn.active {{ background: #fef3c7; border-color: #f59e0b; color: #d97706; }}
    .rev-mode-tabs {{ display: flex; gap: 8px; flex-wrap: wrap; margin: 10px 0; }}
    .rev-mode-btn {{ flex: 1; min-width: 170px; padding: 9px 10px; border-radius: 10px; border: 1px solid var(--border); background: #f8fafc; font-weight: 700; font-size: 0.8rem; cursor: pointer; text-align: left; color: var(--text); }}
    .rev-mode-btn.active {{ background: #e0f2fe; border-color: #0284c7; color: #0369a1; }}
    .card-foot {{ display: flex; justify-content: space-between; align-items: center; gap: 6px; padding-top: 6px; border-top: 1px solid var(--border); }}
    .policy-bilingual {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 10px; margin-top: 14px; padding-top: 14px; border-top: 1px dashed #cbd5e1; }}
    .policy-hi-box {{ background: #f0fdf4; border: 1px solid #bbf7d0; border-radius: 11px; padding: 11px 12px; font-size: 0.8rem; color: #14532d; line-height: 1.45; }}
    .price {{ font-weight: 700; color: var(--green); font-size: 0.96rem; white-space: nowrap; }}
    .mrp {{ text-decoration: line-through; color: var(--muted); font-size: 0.78rem; margin-left: 5px; white-space: nowrap; }}
    .disc-badge {{ background: #dcfce7; color: #166534; padding: 1px 6px; border-radius: 6px; font-size: 0.72rem; font-weight: 700; margin-left: 5px; white-space: nowrap; }}
    .ask-badge {{ background: #fef3c7; color: #92400e; padding: 3px 8px; border-radius: 6px; font-size: 0.76rem; font-weight: 700; white-space: nowrap; }}
    .btn {{ background: var(--primary); color: #fff; border: 0; border-radius: 8px; padding: 8px 12px; font-size: 0.84rem; font-weight: 600; cursor: pointer; white-space: nowrap; flex-shrink: 0; }}
    .btn:hover {{ background: var(--primary-dark); }}
    .btn-outline {{ background: var(--card); color: var(--text); border: 1px solid var(--border); }}
    .cart-bar {{ position: fixed; bottom: 0; left: 0; right: 0; background: #0f172a; color: #fff; padding: 10px 14px; display: flex; justify-content: space-between; align-items: center; gap: 10px; z-index: 20; box-shadow: 0 -4px 18px rgba(15,23,42,0.18); }}
    .modal-bg {{ position: fixed; inset: 0; background: rgba(15,23,42,0.7); display: none; align-items: center; justify-content: center; padding: 14px; z-index: 40; }}
    .modal-bg.open {{ display: flex; }}
    .modal {{ background: var(--card); border-radius: 16px; max-width: 580px; width: 100%; max-height: 90vh; overflow-y: auto; padding: 18px; }}
    .gal-main {{ width: 100%; max-height: 330px; object-fit: contain; background: #f8fafc; border-radius: 10px; border: 1px solid var(--border); display: block; }}
    .gal-thumbs {{ display: flex; gap: 8px; overflow-x: auto; padding: 8px 0 4px; }}
    .gal-thumbs img {{ width: 62px; height: 48px; object-fit: cover; border-radius: 6px; border: 2px solid transparent; cursor: pointer; flex: 0 0 auto; }}
    .gal-thumbs img.active {{ border-color: var(--primary); }}
    .cart-item {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 8px 0; border-bottom: 1px solid var(--border); font-size: 0.88rem; }}
    .qty-ctrl {{ display: flex; align-items: center; gap: 6px; }}
    .qty-ctrl button {{ width: 26px; height: 26px; border: 1px solid var(--border); background: var(--bg); border-radius: 6px; cursor: pointer; }}
    .field {{ width: 100%; margin-top: 8px; }}
    .actions {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }}
    .order-card {{ border: 1px solid var(--border); border-radius: 12px; padding: 12px; background: #f8fafc; margin-bottom: 10px; font-size: 0.85rem; }}
    .track-steps {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 4px; margin-top: 8px; }}
    .track-step {{ text-align: center; padding: 4px 2px; border-radius: 6px; font-size: 0.7rem; font-weight: 600; background: #e2e8f0; color: #475569; }}
    .track-step.done {{ background: #dcfce7; color: #166534; border: 1px solid #86efac; }}
    .track-step.cancelled {{ background: #fee2e2; color: #991b1b; }}
    .ai-banner {{ background: linear-gradient(135deg, #0f172a 0%, #1e293b 65%, #065f46 100%); color: #fff; border-radius: 14px; padding: 14px 16px; margin-bottom: 14px; display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; border: 1px solid #334155; box-shadow: 0 6px 18px rgba(15,23,42,0.12); }}
    .ai-banner-left {{ display: flex; align-items: center; gap: 12px; flex: 1; min-width: 240px; }}
    .ai-avatar {{ width: 42px; height: 42px; border-radius: 12px; background: linear-gradient(135deg, #22c55e, #0ea5e9); display: flex; align-items: center; justify-content: center; flex: 0 0 auto; color: #fff; box-shadow: 0 4px 12px rgba(14,165,233,0.3); }}
    .ai-fab {{ position: fixed; right: 16px; bottom: 72px; z-index: 25; background: linear-gradient(135deg, #0f172a, #0369a1); color: #fff; border: 2px solid #38bdf8; border-radius: 999px; padding: 10px 16px; font-weight: 700; font-size: 0.85rem; cursor: pointer; display: inline-flex; align-items: center; gap: 8px; box-shadow: 0 8px 24px rgba(2,132,199,0.35); transition: transform 0.18s; }}
    .ai-fab:hover {{ transform: translateY(-2px); }}
    .ai-dot {{ width: 9px; height: 9px; border-radius: 50%; background: #4ade80; box-shadow: 0 0 0 3px rgba(74,222,128,0.28); }}
    .ai-chat-log {{ background: #f8fafc; border: 1px solid var(--border); border-radius: 12px; padding: 12px; max-height: 46vh; overflow-y: auto; display: flex; flex-direction: column; gap: 10px; margin: 10px 0; }}
    .ai-msg {{ padding: 10px 12px; border-radius: 12px; font-size: 0.85rem; line-height: 1.48; max-width: 94%; }}
    .ai-msg.bot {{ background: #fff; border: 1px solid var(--border); align-self: flex-start; box-shadow: 0 1px 4px rgba(15,23,42,0.04); }}
    .ai-msg.user {{ background: #0f172a; color: #fff; align-self: flex-end; }}
    .ai-rec-list {{ display: flex; flex-direction: column; gap: 8px; margin-top: 8px; }}
    .ai-rec-card {{ display: flex; gap: 10px; align-items: center; background: #f8fafc; border: 1px solid var(--border); border-radius: 10px; padding: 8px; }}
    .ai-rec-card img {{ width: 58px; height: 48px; object-fit: cover; border-radius: 7px; border: 1px solid var(--border); flex: 0 0 auto; background: #fff; }}
    .ai-rec-body {{ flex: 1; min-width: 0; }}
    .ai-rec-title {{ font-weight: 700; font-size: 0.84rem; color: var(--text); margin-bottom: 2px; }}
    .ai-rec-meta {{ font-size: 0.74rem; color: var(--muted); }}
    .ai-rec-actions {{ display: flex; gap: 5px; flex-wrap: wrap; margin-top: 6px; }}
    .ai-chips {{ display: flex; flex-wrap: wrap; gap: 6px; margin: 6px 0; }}
    .ai-chip {{ background: #e0f2fe; color: #0369a1; border: 1px solid #bae6fd; border-radius: 999px; padding: 6px 11px; font-size: 0.76rem; font-weight: 600; cursor: pointer; }}
    .ai-chip:hover {{ background: #0284c7; color: #fff; border-color: #0284c7; }}
    .ai-input-row {{ display: flex; gap: 8px; margin-top: 8px; }}
    .ai-input-row input {{ flex: 1; }}
    .top-strip {{ background: #090d16; color: #cbd5e1; font-size: 0.74rem; padding: 6px 16px; border-bottom: 1px solid #1e293b; }}
    .top-strip-inner {{ max-width: 1140px; margin: 0 auto; display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; }}
    .trust-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 10px; margin-bottom: 14px; }}
    .trust-card {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 11px 13px; display: flex; align-items: center; gap: 10px; box-shadow: 0 2px 6px rgba(15,23,42,0.03); }}
    .trust-ic {{ width: 34px; height: 34px; border-radius: 9px; background: #e0f2fe; color: #0369a1; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 1rem; flex: 0 0 auto; }}
    .toolbar-row {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; justify-content: space-between; margin-bottom: 12px; background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 10px 12px; }}
    .sort-tabs {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }}
    .sort-tab {{ background: transparent; border: 1px solid transparent; border-radius: 8px; padding: 5px 10px; font-size: 0.78rem; font-weight: 600; color: var(--muted); cursor: pointer; }}
    .sort-tab.active {{ background: #e0f2fe; color: #0369a1; border-color: #bae6fd; }}
    .pin-box {{ display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }}
    .pin-box input {{ padding: 6px 10px; font-size: 0.8rem; width: 140px; border-radius: 8px; }}
    .card-badge-tl {{ position: absolute; top: 7px; left: 7px; background: rgba(255,255,255,0.94); color: #0f172a; font-size: 0.68rem; font-weight: 700; padding: 3px 7px; border-radius: 6px; border: 1px solid #cbd5e1; }}
    .card-badge-tr {{ position: absolute; top: 7px; right: 7px; background: #dc2626; color: #fff; font-size: 0.68rem; font-weight: 800; padding: 3px 7px; border-radius: 6px; }}
    .card-cue {{ font-size: 0.72rem; color: #0369a1; font-weight: 600; display: flex; justify-content: space-between; align-items: center; gap: 6px; }}
    .cmp-btn {{ background: #f8fafc; color: #334155; border: 1px solid var(--border); border-radius: 6px; padding: 2px 7px; font-size: 0.7rem; font-weight: 700; cursor: pointer; }}
    .cmp-btn.active {{ background: #0f172a; color: #fff; border-color: #0f172a; }}
    .cmp-tray {{ position: fixed; left: 16px; bottom: 72px; z-index: 25; background: #0f172a; color: #fff; border: 1px solid #38bdf8; border-radius: 999px; padding: 8px 14px; font-size: 0.8rem; font-weight: 700; display: none; align-items: center; gap: 8px; box-shadow: 0 8px 20px rgba(15,23,42,0.3); }}
    .cmp-tray.show {{ display: inline-flex; }}
    .advisor-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 14px; margin-top: 12px; }}
    .advisor-card {{ background: #f8fafc; border: 1px solid var(--border); border-radius: 12px; overflow: hidden; display: flex; flex-direction: column; }}
    .advisor-card img {{ width: 100%; aspect-ratio: 16/9; object-fit: cover; display: block; }}
    .advisor-card-body {{ padding: 12px; font-size: 0.84rem; }}
    .brands-strip {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }}
    .brand-pill {{ background: #f8fafc; border: 1px solid var(--border); border-radius: 8px; padding: 6px 12px; font-size: 0.78rem; font-weight: 700; color: #1e293b; }}
    .store-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin-top: 12px; }}
    .store-box {{ background: #f8fafc; border: 1px solid var(--border); border-radius: 12px; padding: 12px; font-size: 0.83rem; }}
    .site-footer {{ background: #090d16; color: #cbd5e1; margin-top: 28px; padding: 28px clamp(14px, 2.2vw, 28px) 24px; border-top: 3px solid #0284c7; font-size: 0.82rem; }}
    .footer-grid {{ width: 100%; max-width: 100%; margin: 0 auto; display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 20px; }}
    .footer-col h3 {{ color: #fff; font-size: 0.92rem; margin: 0 0 10px; }}
    .footer-col ul {{ list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; gap: 6px; }}
    .footer-col a {{ color: #94a3b8; text-decoration: none; }}
    .footer-col a:hover {{ color: #fff; }}
    .copyright-bar {{ width: 100%; max-width: 100%; margin: 20px auto 0; padding-top: 14px; border-top: 1px solid #1e293b; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; font-size: 0.76rem; color: #94a3b8; }}
    .cmp-table {{ width: 100%; border-collapse: collapse; font-size: 0.82rem; margin-top: 8px; }}
    .cmp-table th, .cmp-table td {{ border: 1px solid var(--border); padding: 8px; text-align: left; vertical-align: top; }}
    .cmp-table th {{ background: #f8fafc; width: 110px; color: var(--muted); }}
    @media (max-width: 640px) {{
      body {{ padding-bottom: 124px; }}
      .hero {{ padding: 9px 10px; }}
      .hero h1 {{ font-size: 0.98rem; }}
      .hero-sub {{ font-size: 0.67rem; }}
      .hdr-icon-btn {{ padding: 5px 8px; font-size: 0.72rem; }}
      .hdr-ai-label {{ display: none; }}
      .profile-trigger {{ padding: 3px 8px 3px 3px; font-size: 0.72rem; gap: 5px; }}
      .avatar-circle {{ width: 25px; height: 25px; flex: 0 0 25px; }}
      .main {{ padding: 8px 8px; }}
      .catalog-layout {{ gap: 8px; align-items: flex-start; }}
      .side-cat-rail {{
        width: 78px; flex: 0 0 78px; padding: 6px 4px; border-radius: 11px;
        top: 62px; max-height: calc(100vh - 134px); gap: 6px;
      }}
      .side-cat-title {{ font-size: 0.62rem; text-align: center; padding: 2px 2px 5px; }}
      .rail-cat-btn {{ flex-direction: column; align-items: center; text-align: center; padding: 6px 3px; gap: 4px; border-radius: 9px; }}
      .rail-cat-btn.active::before {{ left: 0; top: 8px; bottom: 8px; width: 3px; }}
      .rail-ic {{ width: 38px; height: 38px; flex: 0 0 38px; border-radius: 10px; }}
      .rail-name {{ font-size: 0.65rem; line-height: 1.15; }}
      .rail-cnt {{ display: none; }}
      .grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 7px; }}
      .card {{ padding: 7px; border-radius: 11px; gap: 5px; min-width: 0; overflow: hidden; }}
      .ask-badge {{ white-space: normal; font-size: 0.66rem; line-height: 1.25; padding: 2px 6px; max-width: 100%; }}
      .meta-row {{ font-size: 0.64rem; }}
      .brand-tag {{ font-size: 0.64rem; padding: 1px 6px; }}
      .thumb-wrap {{ aspect-ratio: 1 / 1; }}
      .card h2 {{ font-size: 0.78rem; line-height: 1.25; }}
      .card p {{ display: none; }}
      .card-cue {{ font-size: 0.63rem; }}
      .card-cue span {{ display: none; }}
      .price-pill {{ font-size: 0.74rem; padding: 2px 5px; }}
      .mrp {{ font-size: 0.66rem; margin-left: 2px; }}
      .off-line {{ font-size: 0.66rem; padding-bottom: 3px; }}
      .card-add-float {{ padding: 3px 8px; font-size: 0.68rem; border-radius: 6px; }}
      .card-qty-float button {{ padding: 3px 6px; font-size: 0.72rem; }}
      .card-foot {{ padding-top: 5px; gap: 4px; }}
      .card-foot .btn {{ padding: 5px 7px; font-size: 0.68rem; }}
      .banner-grid {{ grid-template-columns: 1fr; gap: 8px; margin-bottom: 10px; }}
      .banner-grid img {{ height: auto; aspect-ratio: auto; object-fit: contain; max-height: 185px; }}
      .ai-banner {{ padding: 12px; gap: 10px; margin-bottom: 10px; }}
      .trust-grid {{ grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 10px; }}
      .trust-card {{ padding: 9px 10px; gap: 8px; }}
      .trust-ic {{ width: 28px; height: 28px; font-size: 0.85rem; }}
      #quickFilters {{ flex-wrap: nowrap; overflow-x: auto; -webkit-overflow-scrolling: touch; scrollbar-width: none; padding-bottom: 4px; margin-bottom: 8px; }}
      .controls {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }}
      .controls input[type="search"] {{ grid-column: 1 / -1; }}
      .toolbar-row {{ padding: 7px 9px; gap: 6px; }}
      .sort-tabs {{ width: 100%; flex-wrap: nowrap; overflow-x: auto; -webkit-overflow-scrolling: touch; scrollbar-width: none; padding-bottom: 2px; }}
      .sort-tab {{ flex: 0 0 auto; white-space: nowrap; }}
      .pin-box {{ width: 100%; justify-content: flex-start; }}
      .pin-box input {{ flex: 0 0 112px; width: 112px; }}
      .cart-bar {{ padding: 9px 10px; gap: 8px; }}
      .cart-bar .btn {{ padding: 7px 10px; font-size: 0.78rem; }}
      .ai-fab {{ right: 10px; bottom: 68px; padding: 8px 12px; font-size: 0.78rem; }}
      .cmp-tray {{ left: 10px; bottom: 68px; padding: 7px 11px; font-size: 0.76rem; }}
      .modal {{ padding: 14px; }}
    }}
  </style>
</head>
<body>
  <header class="hero">
    <div class="wrap header-bar">
      <div class="brand-left">
        <h1 id="heroShopName">{shop_name}</h1>
        <p class="hero-sub">Electronics &bull; CCTV &bull; Inverters &amp; Solar</p>
      </div>
      <div class="header-right">
        <button type="button" class="hdr-icon-btn hdr-ai-btn" id="heroAiOpenBtn" title="Open AI Tech Advisor" aria-label="Open AI Tech Advisor">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="8" width="18" height="12" rx="3"/><path d="M12 2v6"/><circle cx="9" cy="14" r="1.5" fill="currentColor"/><circle cx="15" cy="14" r="1.5" fill="currentColor"/></svg>
          <span class="hdr-ai-label">AI Advisor</span>
        </button>
        <button type="button" class="profile-trigger" id="accountMenuBtn" aria-expanded="false" aria-haspopup="true" title="Customer Profile, Order Tracker & Dealer Portal">
          <span class="avatar-circle" id="hdrAvatarCircle">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
          </span>
          <span id="hdrAccountLabel">Login</span>
          <span style="font-size:0.65rem;color:#475569;">▾</span>
        </button>

        <div class="acct-menu" id="accountDropdown" role="menu">
          <div id="acctSignedOutView" style="display:flex;flex-direction:column;gap:8px;">
            <div style="font-size:0.78rem;font-weight:800;color:#0f172a;">Customer Profile &amp; Order Tracker</div>
            <button type="button" class="acct-google-btn" id="ddGoogleBtn">
              <svg width="16" height="16" viewBox="0 0 48 48" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.1H42V20H24v8h11.3C33.6 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 8 3l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.6-.4-3.9z"/><path fill="#FF3D00" d="m6.3 14.7 6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 8 3l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2A12 12 0 0 1 24 36c-5.2 0-9.6-3.3-11.3-7.9l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.1H42V20H24v8h11.3a12 12 0 0 1-4.1 5.6l6.2 5.2C36.9 39.3 44 34 44 24c0-1.3-.1-2.6-.4-3.9z"/></svg>
              <span>Continue with Google</span>
            </button>
            <button type="button" class="acct-item" id="custLoginOpenBtn">
              <span>📦 Customer Login &amp; Track Orders</span>
              <span style="color:#64748b;">›</span>
            </button>
          </div>

          <div id="acctSignedInView" style="display:none;flex-direction:column;gap:8px;">
            <div class="acct-head">
              <span class="avatar-circle" id="ddAvatarCircle" style="width:36px;height:36px;flex:0 0 36px;"></span>
              <div style="min-width:0;flex:1;">
                <div id="ddUserName" style="font-weight:800;font-size:0.86rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">Customer</div>
                <div id="ddUserEmail" style="font-size:0.72rem;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">-</div>
                <span id="ddRoleBadge" style="display:inline-block;margin-top:2px;font-size:0.65rem;font-weight:800;padding:1px 7px;border-radius:999px;background:#dcfce7;color:#166534;">Customer Profile</span>
              </div>
            </div>
            <button type="button" class="acct-item" id="ddTrackOrdersBtn">
              <span>📦 My Profile &amp; Order Tracker</span>
              <span style="color:#0284c7;">View ›</span>
            </button>
            <a id="dealerOpsLinkPill" class="acct-item" href="./ops/" style="display:none;background:#e0f2fe;border-color:#bae6fd;color:#0369a1;">
              <span>🛠️ Open Ops Dashboard</span>
              <span>↗</span>
            </a>
            <button type="button" class="acct-item" id="ddLogoutBtn" style="color:#dc2626;">
              <span>Sign Out</span>
              <span>⎋</span>
            </button>
          </div>

          <div style="border-top:1px solid var(--border);padding-top:8px;display:flex;flex-direction:column;gap:6px;">
            <button type="button" class="acct-item" id="dealerLoginOpenBtn" style="padding:7px 10px;font-size:0.76rem;color:#334155;">
              <span>🔐 Dealer / Manager / Staff Portal</span>
              <span>›</span>
            </button>
            <div class="acct-links">
              <a id="heroGoogleShopPill" class="acct-chip-link" style="{'' if google_shop_url else 'display:none;'}" href="{google_shop_url or '#'}" target="_blank" rel="noopener">Google Shop &amp; Map</a>
              <a id="heroWaPill" class="acct-chip-link" style="background:#dcfce7;color:#166534;{'' if (wa_digits and wa_display) else 'display:none;'}" href="https://wa.me/{wa_digits or ''}" target="_blank" rel="noopener">WhatsApp</a>
              <a id="heroJustdialPill" class="acct-chip-link" style="background:#fef3c7;color:#92400e;{'' if justdial else 'display:none;'}" href="{justdial or '#'}" target="_blank" rel="noopener">Justdial</a>
            </div>
          </div>
        </div>
      </div>
    </div>
  </header>

  <main class="wrap main">
    <div class="banner-grid" id="secBanners">
      <img id="bannerImg1" src="images/banner_ss_enterprises.jpg" alt="SS Enterprises Belsand Official Store Banner" />
      <img id="bannerImg2" src="images/banner_dinesh_shop.jpg" alt="SS Enterprises DishTV &amp; Dinesh Pe Counter" />
    </div>
    <section class="ai-banner" id="secAiAdvisor">
      <div class="ai-banner-left">
        <div class="ai-avatar" aria-hidden="true">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="8" width="18" height="12" rx="3"/><path d="M12 2v6"/><circle cx="9" cy="14" r="1.5" fill="currentColor"/><circle cx="15" cy="14" r="1.5" fill="currentColor"/><path d="M9 17.5h6"/></svg>
        </div>
        <div>
          <div style="font-weight:800;font-size:0.96rem;">SS Smart Tech Advisor — AI Product Recommender</div>
          <div id="promoSubtitleText" style="font-size:0.8rem;color:#cbd5e1;">सही CCTV सेट, इन्वर्टर-बैटरी बैकअप, गाँव के लिए SIM Wi-Fi या होम अप्लायंस सेकंडों में चुनें (Hindi / Hinglish / English)</div>
        </div>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <button type="button" class="btn" id="bannerAiOpenBtn" style="background:#22c55e;color:#052e16;font-weight:800;">Open AI Advisor</button>
        <button type="button" class="btn" style="background:rgba(255,255,255,0.14);border:1px solid rgba(255,255,255,0.25);" onclick="openAiPreset('cctv')">📷 CCTV Guide</button>
        <button type="button" class="btn" style="background:rgba(255,255,255,0.14);border:1px solid rgba(255,255,255,0.25);" onclick="openAiPreset('power')">🔋 Inverter Combo</button>
      </div>
    </section>
    <section class="trust-grid" id="secTrustStrip">
      <div class="trust-card"><div class="trust-ic">✓</div><div><div id="trust1T" style="font-weight:700;font-size:0.86rem;">Official Brand Warranty</div><div id="trust1S" style="font-size:0.74rem;color:var(--muted);">Genuine CP Plus, Okaya, Exide, Luminous &amp; Samsung</div></div></div>
      <div class="trust-card"><div class="trust-ic">₹</div><div><div id="trust2T" style="font-weight:700;font-size:0.86rem;">Official GST Invoice</div><div id="trust2S" style="font-size:0.74rem;color:var(--muted);">Verified Tax Billing ({gstin or "10CRYPK8054K1Z8"})</div></div></div>
      <div class="trust-card"><div class="trust-ic">⏱</div><div><div id="trust3T" style="font-weight:700;font-size:0.86rem;">48h Local Delivery &amp; Setup</div><div id="trust3S" style="font-size:0.74rem;color:var(--muted);">Belsand PIN 843316 + 20 km service zone</div></div></div>
      <div class="trust-card"><div class="trust-ic">🔒</div><div><div id="trust4T" style="font-weight:700;font-size:0.86rem;">Secure Prepaid UPI</div><div id="trust4S" style="font-size:0.74rem;color:var(--muted);">Direct UPI ({upi_id or "9931084367@ybl"}) + Live Tracking</div></div></div>
    </section>
    <section class="catalog-layout" id="catalogBrowser">
      <aside id="catChips" class="side-cat-rail" aria-label="Product Categories Sidebar"></aside>
      <div class="catalog-stage">
        <div id="quickFilters" class="cat-chips">
          <button type="button" class="chip active" data-qmode="all" onclick="setQuickMode('all', this)">All Items</button>
          <button type="button" class="chip" data-qmode="u2k" onclick="setQuickMode('u2k', this)">Under ₹2,000</button>
          <button type="button" class="chip" data-qmode="2k5k" onclick="setQuickMode('2k5k', this)">₹2k – ₹5k</button>
          <button type="button" class="chip" data-qmode="5k15k" onclick="setQuickMode('5k15k', this)">₹5k – ₹15k</button>
          <button type="button" class="chip" data-qmode="15kplus" onclick="setQuickMode('15kplus', this)">₹15,000+</button>
          <button type="button" class="chip" data-qmode="install" onclick="setQuickMode('install', this)">Install Support</button>
          <button type="button" class="chip" data-qmode="priced" onclick="setQuickMode('priced', this)">Priced Now</button>
        </div>
        <div class="controls">
          <input id="searchBox" type="search" placeholder="Search Sofa, Almirah, Cooler, TV, Inverter, Battery, CCTV..." />
          <select id="catFilter"><option value="">All Categories</option></select>
          <select id="brandFilter"><option value="">All Brands</option></select>
        </div>
        <div class="toolbar-row">
          <div class="sort-tabs">
            <span style="font-size:0.76rem;font-weight:700;color:var(--muted);margin-right:4px;">Sort By:</span>
            <button type="button" class="sort-tab active" onclick="setSortMode('default', this)">Popularity</button>
            <button type="button" class="sort-tab" onclick="setSortMode('price_asc', this)">Price: Low to High</button>
            <button type="button" class="sort-tab" onclick="setSortMode('price_desc', this)">Price: High to Low</button>
            <button type="button" class="sort-tab" onclick="setSortMode('disc_desc', this)">Highest Discount</button>
          </div>
          <div class="pin-box">
            <input id="pinInput" type="text" maxlength="6" placeholder="Check PIN (843316)" value="843316" />
            <button type="button" class="btn btn-outline" id="pinCheckBtn" style="padding:6px 10px;font-size:0.76rem;">Check</button>
            <span id="pinResult" style="font-size:0.74rem;font-weight:700;color:#166534;">48h Delivery Available (843316)</span>
          </div>
        </div>
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:10px;">
          <div id="countText" style="font-size:0.84rem;color:var(--muted);"></div>
          <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
            <span id="geoBadge" style="background:#e0f2fe;color:#0369a1;padding:4px 10px;border-radius:999px;font-size:0.78rem;font-weight:600;">Detecting delivery area...</span>
            <button type="button" id="gpsDetectBtn" class="btn btn-outline" style="padding:4px 10px;font-size:0.76rem;">Use Exact GPS</button>
          </div>
        </div>
        <div id="grid" class="grid"></div>
      </div>
    </section>

    <section id="secReviews" style="margin-top:20px;background:var(--card);border:1px solid var(--border);border-radius:14px;padding:16px;">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">
        <div>
          <h2 style="margin:0;font-size:1.08rem;">Customer Ratings &amp; Verified Reviews</h2>
          <p id="revSummarySub" style="margin:3px 0 0;font-size:0.82rem;color:var(--muted);">Only verified delivered online orders or Belsand showroom visitors can submit a rating.</p>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;">
          <select id="revSourceFilter" style="padding:6px 10px;font-size:0.8rem;">
            <option value="">All Verified Reviews</option>
            <option value="online_delivery">Delivered Online Orders</option>
            <option value="shop_visit">Belsand Shop Visits</option>
          </select>
          <select id="revProdFilter" style="padding:6px 10px;font-size:0.8rem;max-width:210px;">
            <option value="">All Products</option>
          </select>
          <button type="button" class="btn" style="background:#d97706;" onclick="openProductReviews()">★ Rate a Product</button>
        </div>
      </div>
      <div id="reviewsWallGrid" class="rev-grid"></div>
    </section>
    <section id="secShowroomDesk" style="margin-top:24px;background:var(--card);border:1px solid var(--border);border-radius:14px;padding:16px;">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
        <div>
          <h2 style="margin:0;font-size:1.08rem;">Expert Showroom Advisory &amp; Local Dispatch Desk</h2>
          <p style="margin:3px 0 0;font-size:0.82rem;color:var(--muted);">Real installation guidance, power-load planning, and 48-hour dispatch across Belsand (PIN 843316) &amp; 20 km.</p>
        </div>
        <button type="button" class="btn" style="background:#0f766e;" onclick="openAiModal()">Ask AI Tech Advisor</button>
      </div>
      <div class="advisor-grid">
        <div class="advisor-card">
          <img src="images/brand_advisor_cctv.jpg" alt="SS Enterprises Belsand CCTV Security Showroom Advisor" loading="lazy" />
          <div class="advisor-card-body">
            <strong>CCTV &amp; Networking Consultation</strong>
            <p style="margin:4px 0 0;color:var(--muted);font-size:0.79rem;">2/4/8 CP Plus HD &amp; Wi-Fi camera setup planning, DVR storage calculation &amp; live phone app configuration.</p>
          </div>
        </div>
        <div class="advisor-card">
          <img src="images/brand_advisor_power.jpg" alt="SS Enterprises Power Backup and Solar Specialist" loading="lazy" />
          <div class="advisor-card-body">
            <strong>Inverter, Battery &amp; Solar Load Guide</strong>
            <p style="margin:4px 0 0;color:var(--muted);font-size:0.79rem;">Side-by-side comparison of Okaya, Exide, Luminous &amp; Microtek backup duration and solar PCU options.</p>
          </div>
        </div>
        <div class="advisor-card">
          <img src="images/brand_service_team.jpg" alt="SS Enterprises Local Dispatch and Setup Team" loading="lazy" />
          <div class="advisor-card-body">
            <strong>Belsand 20 km Dispatch &amp; GST Support</strong>
            <p style="margin:4px 0 0;color:var(--muted);font-size:0.79rem;">Carefully checked packaging, official GST invoice ({gstin or "10CRYPK8054K1Z8"}), and doorstep installation assistance.</p>
          </div>
        </div>
      </div>
    </section>

    <section id="secShopPhotos" style="margin-top:20px;background:var(--card);border:1px solid var(--border);border-radius:14px;padding:16px;">
      <h2 style="margin:0 0 10px;font-size:1.05rem;">Inside Our Belsand Shop (8 Real Store Photos)</h2>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;">
        <img src="images/shop_in_06.jpg" alt="SS Enterprises Belsand full shop interior" loading="lazy" style="width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:10px;border:1px solid var(--border);" />
        <img src="images/shop_in_05.jpg" alt="Microtek Luminous Okaya batteries counter" loading="lazy" style="width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:10px;border:1px solid var(--border);" />
        <img src="images/shop_in_08.jpg" alt="Samsung Crystal UHD and Xiaomi Google TV" loading="lazy" style="width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:10px;border:1px solid var(--border);" />
        <img src="images/shop_in_01.jpg" alt="SS Enterprises electronics and Imou camera shelves" loading="lazy" style="width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:10px;border:1px solid var(--border);" />
        <img src="images/shop_in_04.jpg" alt="Air cooler fans and CP Plus stock" loading="lazy" style="width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:10px;border:1px solid var(--border);" />
        <img src="images/shop_in_03.jpg" alt="Microtek Amaze inverters and party speakers" loading="lazy" style="width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:10px;border:1px solid var(--border);" />
        <img src="images/shop_in_07.jpg" alt="Tubular batteries closeup" loading="lazy" style="width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:10px;border:1px solid var(--border);" />
        <img src="images/shop_in_02.jpg" alt="Appliances and steel almirahs" loading="lazy" style="width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:10px;border:1px solid var(--border);" />
      </div>
    </section>

    <section id="secStoreInfo" style="margin-top:20px;background:var(--card);border:1px solid var(--border);border-radius:14px;padding:16px;">
      <h2 id="brandsHeading" style="margin:0 0 6px;font-size:1.05rem;">Brands Available at {shop_name}</h2>
      <div class="brands-strip">
        <span class="brand-pill">CP Plus</span><span class="brand-pill">Okaya</span><span class="brand-pill">Exide</span>
        <span class="brand-pill">Luminous</span><span class="brand-pill">Microtek / Amaze</span><span class="brand-pill">Samsung</span>
        <span class="brand-pill">Xiaomi</span><span class="brand-pill">Dish TV</span><span class="brand-pill">Voltas / Bajaj</span>
        <span class="brand-pill">Zebronics</span><span class="brand-pill">Sparsh</span><span class="brand-pill">Imou</span><span class="brand-pill">Lucas</span>
      </div>
      <div class="store-grid">
        <div class="store-box">
          <strong>Store Address &amp; Landmark</strong>
          <p id="storeAddressText" style="margin:4px 0 0;color:var(--muted);">{address}<br>Landmark: Near Belsand Middle School</p>
        </div>
        <div class="store-box">
          <strong>Opening Hours &amp; Delivery Radius</strong>
          <p id="storeHoursText" style="margin:4px 0 0;color:var(--muted);">Monday – Sunday: {hours_display or "8:00 AM - 8:00 PM"}<br>Covered PINs (20 km): 843301, 843316, 843325, 843327, 843328, 843329</p>
        </div>
        <div class="store-box">
          <strong>Accepted Payments &amp; Billing</strong>
          <p id="storePaymentText" style="margin:4px 0 0;color:var(--muted);">Prepaid Only: UPI ({upi_id or "9931084367@ybl"}), QR Scan &amp; Online Transfer<br>Official GSTIN: {gstin or "10CRYPK8054K1Z8"}</p>
        </div>
        <div class="store-box">
          <strong>Visit, Directions &amp; Support</strong>
          <div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:6px;">
            <a id="infoWaBtn" class="btn" style="padding:5px 10px;font-size:0.75rem;text-decoration:none;background:#16a34a;{'' if wa_digits else 'display:none;'}" href="https://wa.me/{wa_digits or ''}" target="_blank" rel="noopener">WhatsApp Support</a>
            <a id="infoGoogleShopBtn" class="btn" style="padding:5px 10px;font-size:0.75rem;text-decoration:none;background:#1a73e8;{'' if google_shop_url else 'display:none;'}" href="{google_shop_url or '#'}" target="_blank" rel="noopener">Google Shop</a>
            <a id="infoMapsBtn" class="btn btn-outline" style="padding:5px 10px;font-size:0.75rem;text-decoration:none;{'' if maps_url else 'display:none;'}" href="{maps_url or '#'}" target="_blank" rel="noopener">Get Directions</a>
            <a id="infoJustdialBtn" class="btn btn-outline" style="padding:5px 10px;font-size:0.75rem;text-decoration:none;{'' if justdial else 'display:none;'}" href="{justdial or '#'}" target="_blank" rel="noopener">Justdial</a>
            <a id="infoFbBtn" class="btn btn-outline" style="padding:5px 10px;font-size:0.75rem;text-decoration:none;display:none;" href="#" target="_blank" rel="noopener">Facebook</a>
            <a id="infoIgBtn" class="btn btn-outline" style="padding:5px 10px;font-size:0.75rem;text-decoration:none;display:none;" href="#" target="_blank" rel="noopener">Instagram</a>
          </div>
        </div>
      </div>
      <div class="policy-bilingual" id="secPolicyBilingual">
        <div class="policy-hi-box">
          <strong>Prepaid UPI व डिलीवरी नीति (48 घंटे):</strong><br>
          सभी ऑनलाइन ऑर्डर केवल <strong>Prepaid UPI ({upi_id or "9931084367@ybl"})</strong> द्वारा कन्फर्म होते हैं (COD उपलब्ध नहीं है)। बेलसंड (`843316`) से 20 किमी दायरे में 48 घंटे में सुरक्षित डिलीवरी व आधिकारिक GST बिल मिलता है।
        </div>
        <div class="policy-hi-box" style="background:#f8fafc;border-color:var(--border);color:#1e293b;">
          <strong>वारंटी व रिप्लेसमेंट गाइड (Warranty &amp; Support):</strong><br>
          हर ब्रांडेड प्रोडक्ट पर कंपनी वारंटी मिलती है। किसी भी मैन्युफैक्चरिंग खराबी पर 7 दिन के अंदर दुकान पर आसान रिप्लेसमेंट सहायता व पैकेजिंग चेकिंग सपोर्ट उपलब्ध है।
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer" id="secSiteFooter">
    <div class="footer-grid">
      <div class="footer-col">
        <h3 id="footerShopName">{shop_name}</h3>
        <p style="margin:0 0 8px;color:#94a3b8;line-height:1.5;">Authorized local electronics, CP Plus CCTV surveillance, Okaya/Exide/Luminous power backup, Wi-Fi networking, home appliances &amp; steel/wooden furniture store serving Belsand and surrounding 20 km.</p>
        <div><strong>GSTIN:</strong> <span id="footerGstin">{gstin or "10CRYPK8054K1Z8"}</span></div>
      </div>
      <div class="footer-col">
        <h3>Quick Categories</h3>
        <ul>
          <li><a href="#catChips" onclick="selectCatChip('Security & Surveillance')">CCTV &amp; Security Systems</a></li>
          <li><a href="#catChips" onclick="selectCatChip('Home Appliances & Power Backup')">Inverters, Batteries &amp; TV</a></li>
          <li><a href="#catChips" onclick="selectCatChip('Networking & Internet Devices')">Wi-Fi &amp; SIM Routers</a></li>
          <li><a href="#catChips" onclick="selectCatChip('Furniture & Steel Almirah')">Sofas &amp; Steel Almirahs</a></li>
        </ul>
      </div>
      <div class="footer-col">
        <h3>Store Policies</h3>
        <ul>
          <li>Payment Policy: Prepaid Only (UPI / Online)</li>
          <li>Delivery Window: Within 48 Hours (20 km of 843316)</li>
          <li>Warranty: Manufacturer Warranty Support on Branded Goods</li>
          <li>Returns/Exchange: 7-Day Defective Replacement at Store</li>
        </ul>
      </div>
      <div class="footer-col">
        <h3>Customer Support &amp; Portals</h3>
        <ul>
          <li id="footerWa">Call / WhatsApp: {wa_display or "+919931084367"}</li>
          <li id="footerHours">Hours: {hours_display or "8:00 AM - 8:00 PM Daily"}</li>
          <li id="footerGoogleShopLi" style="{'' if google_shop_url else 'display:none;'}"><a id="footerGoogleShopLink" href="{google_shop_url or '#'}" target="_blank" rel="noopener">Google Shop (Maps &amp; Reviews)</a></li>
          <li id="footerJustdialLi" style="{'' if justdial else 'display:none;'}"><a id="footerJustdialLink" href="{justdial or '#'}" target="_blank" rel="noopener">Justdial Store Listing</a></li>
          <li><a href="./ops/">Staff &amp; Dealer Ops Portal</a></li>
          <li><a href="./whatsapp/">WhatsApp Catalog Helper</a></li>
        </ul>
      </div>
    </div>
    <div class="copyright-bar">
      <span id="footerCopyrightText">&copy; 2026 {shop_name}. All Rights Reserved.</span>
      <span>All third-party brand names, logos, and trademarks are the property of their respective manufacturers.</span>
    </div>
  </footer>

  <div class="cart-bar">
    <div class="wrap" style="width:100%;display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:nowrap;">
      <div style="min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">
        <strong id="cartCount">0 items</strong>
        <span id="cartTotal" style="margin-left:6px;color:#86efac;font-size:0.84rem;"></span>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:nowrap;flex-shrink:0;">
        <button class="btn" id="barWaBtn" style="background:#16a34a;">WhatsApp</button>
        <button class="btn" id="openCartBtn">Cart &amp; Pay</button>
      </div>
    </div>
  </div>

  <div class="modal-bg" id="cartModal">
    <div class="modal">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <h2 style="margin:0;font-size:1.1rem;">Your Order / Enquiry Cart</h2>
        <button class="btn btn-outline" id="closeCartBtn">Close</button>
      </div>
      <div id="cartItems" style="margin:10px 0;"></div>
      <div id="upiPayBox" style="background:#f8fafc;border:1px solid var(--border);border-radius:10px;padding:10px;margin:8px 0;text-align:center;display:{'block' if upi_id else 'none'};">
        <div style="font-size:0.84rem;font-weight:700;margin-bottom:6px;">Step 1: Pay Prepaid via UPI</div>
        <img id="upiQrImg" src="{upi_qr or 'images/upi_qr.png'}" alt="UPI QR Code" style="width:150px;height:150px;object-fit:contain;border-radius:8px;border:1px solid var(--border);background:#fff;margin:0 auto 6px;display:{'block' if upi_qr else 'none'};" />
        <div style="font-size:0.84rem;margin-bottom:4px;">UPI ID: <strong id="upiIdDisplay">{upi_id}</strong> | <span id="upiPayTotal" style="color:#166534;font-weight:700;">Payable: Cart Total</span></div>
        <div style="display:flex;gap:6px;justify-content:center;flex-wrap:wrap;margin-top:6px;">
          <button type="button" class="btn btn-outline" id="copyUpiBtn" style="padding:5px 10px;font-size:0.78rem;">Copy UPI ID</button>
          <a id="upiDeepLink" class="btn" style="padding:5px 10px;font-size:0.78rem;text-decoration:none;" href="#">Open UPI App to Pay</a>
          <button type="button" class="btn" id="waPayShareBtn" style="padding:5px 10px;font-size:0.78rem;background:#16a34a;">Send Payment Details on WhatsApp</button>
        </div>
      </div>
      <p id="cartCustStatus" style="font-size:0.78rem;color:#0369a1;margin:0 0 6px;font-weight:600;"></p>
      <input id="custName" class="field" type="text" placeholder="Your Name" />
      <input id="custPhone" class="field" type="tel" placeholder="Your Mobile Number (Optional)" />
      <input id="custArea" class="field" type="text" placeholder="Village / Area (e.g. Belsand, Sitamarhi, Riga)" />
      <select id="payMode" class="field">
        <option value="Prepaid UPI (Pay Before Dispatch)">Payment: Prepaid UPI (Pay Before Dispatch)</option>
        <option value="Prepaid Online (Razorpay / Cashfree)">Payment: Prepaid Online (Razorpay / Cashfree)</option>
      </select>
      <input id="payRef" class="field" type="text" placeholder="UPI / Payment Transaction Ref ID (required after payment)" />
      <div class="actions">
        <button class="btn" id="waOrderBtn" style="flex:1;background:#16a34a;">Send Order on WhatsApp</button>
        <button class="btn btn-outline" id="copyOrderBtn">Copy Summary</button>
      </div>
      <p id="orderHint" style="font-size:0.78rem;color:var(--muted);margin:8px 0 0;"></p>
    </div>
  </div>

  <div class="modal-bg" id="galleryModal">
    <div class="modal">
      <div style="display:flex;justify-content:space-between;align-items:start;gap:10px;margin-bottom:10px;">
        <div>
          <div id="galMeta" style="font-size:0.76rem;color:var(--muted);"></div>
          <h2 id="galTitle" style="margin:2px 0 0;font-size:1.12rem;"></h2>
        </div>
        <button class="btn btn-outline" id="closeGalBtn" type="button">Close</button>
      </div>
      <img id="galMainImg" class="gal-main" src="" alt="Product preview" />
      <div id="galThumbs" class="gal-thumbs"></div>
      <p id="galDesc" style="font-size:0.86rem;color:var(--muted);margin:8px 0;"></p>
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;padding-top:8px;border-top:1px solid var(--border);">
        <div id="galPrice"></div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <button class="btn" id="galRateBtn" type="button" style="background:#d97706;">★ Rate / Reviews</button>
          <button class="btn" id="galWaBtn" type="button" style="background:#25D366;">Order / Ask on WhatsApp</button>
          <button class="btn" id="galAddBtn" type="button">+ Add to Cart</button>
        </div>
      </div>
      <div id="galReviewsBox" style="margin-top:14px;padding-top:12px;border-top:1px dashed #cbd5e1;"></div>
    </div>
  </div>

  <div class="modal-bg" id="reviewModal">
    <div class="modal" style="max-width:540px;">
      <div style="display:flex;justify-content:space-between;align-items:start;gap:10px;margin-bottom:10px;">
        <div>
          <h2 style="margin:0;font-size:1.12rem;">Rate &amp; Review Product</h2>
          <p style="margin:2px 0 0;font-size:0.78rem;color:var(--muted);">Online order delivery complete hone par ya Belsand showroom visit code se rating karein</p>
        </div>
        <button class="btn btn-outline" id="closeReviewModalBtn" type="button">Close</button>
      </div>
      <label style="display:block;font-size:0.8rem;font-weight:700;margin-bottom:4px;">Select Product</label>
      <select id="revSkuSelect" class="field" style="margin-top:0;"></select>
      <div id="revAuthBox" style="margin-top:10px;padding:10px;border-radius:10px;background:#f8fafc;border:1px solid var(--border);font-size:0.82rem;"></div>
      <div class="rev-mode-tabs">
        <button type="button" class="rev-mode-btn active" id="revModeOnlineBtn" onclick="setReviewMode('online_delivery')">
          <div>📦 Online Delivery Verified</div>
          <div style="font-size:0.72rem;font-weight:500;color:var(--muted);margin-top:2px;">Unlocks after order status is Delivered</div>
        </button>
        <button type="button" class="rev-mode-btn" id="revModeShopBtn" onclick="setReviewMode('shop_visit')">
          <div>🏪 Visited Belsand Shop</div>
          <div style="font-size:0.72rem;font-weight:500;color:var(--muted);margin-top:2px;">Checked / bought at SS Enterprises shop</div>
        </button>
      </div>
      <div id="revEligibilityBox" style="padding:10px;border-radius:10px;font-size:0.8rem;margin-bottom:10px;"></div>
      <div id="revShopCodeRow" style="display:none;margin-bottom:10px;">
        <label style="display:block;font-size:0.78rem;font-weight:700;margin-bottom:4px;">Showroom Visit Verification Code (ask at Belsand counter)</label>
        <input id="revVisitCodeIn" class="field" style="margin-top:0;" type="text" maxlength="20" placeholder="Enter Shop Visit Code (e.g. from counter QR)" />
      </div>
      <div>
        <div style="font-size:0.8rem;font-weight:700;">Your Star Rating</div>
        <div class="star-picker" id="revStarPicker">
          <button type="button" class="star-btn active" data-star="1">★</button>
          <button type="button" class="star-btn active" data-star="2">★</button>
          <button type="button" class="star-btn active" data-star="3">★</button>
          <button type="button" class="star-btn active" data-star="4">★</button>
          <button type="button" class="star-btn active" data-star="5">★</button>
        </div>
      </div>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:8px;">
        <input id="revNameIn" class="field" style="margin-top:0;" type="text" maxlength="100" placeholder="Your Name (e.g. Rahul Kumar)" />
        <input id="revAreaIn" class="field" style="margin-top:0;" type="text" maxlength="100" placeholder="Village / Area (e.g. Belsand)" />
      </div>
      <textarea id="revCommentIn" class="field" rows="3" maxlength="1000" placeholder="Share product quality, backup, camera clarity, or showroom experience..." style="padding:10px 12px;border:1px solid var(--border);border-radius:10px;font-family:inherit;font-size:0.86rem;"></textarea>
      <div class="actions">
        <button type="button" class="btn" id="revSubmitBtn" style="flex:1;background:#16a34a;">Submit Verified Review</button>
      </div>
      <p id="revSubmitMsg" style="font-size:0.8rem;margin:8px 0 0;min-height:18px;"></p>
    </div>
  </div>

  <div class="modal-bg" id="dealerLoginModal">
    <div class="modal" style="max-width:440px;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
        <div>
          <h2 style="margin:0;font-size:1.12rem;">Dealer / Manager Portal Login</h2>
          <p style="margin:2px 0 0;font-size:0.78rem;color:var(--muted);">{shop_name} — Stock, Orders, Bill Book &amp; Cash Tracking</p>
        </div>
        <button class="btn btn-outline" id="closeDealerLoginBtn" type="button">Close</button>
      </div>
      <div id="dlSignedOutBox">
        <button type="button" id="dlGoogleBtn" class="btn" style="width:100%;margin-bottom:10px;">Sign in with Google (Dealer / Owner)</button>
        <form id="dlEmailForm" style="display:flex;flex-direction:column;gap:8px;">
          <input id="dlEmailIn" type="email" placeholder="Dealer / Manager / Staff Email" required />
          <input id="dlPassIn" type="password" placeholder="Password" required />
          <button type="submit" class="btn" style="background:#16a34a;">Sign in with Email</button>
        </form>
        <div style="text-align:center;margin:12px 0 8px;font-size:0.78rem;color:var(--muted);">OR OFFLINE / PIN PORTAL</div>
        <a href="./ops/" class="btn btn-outline" style="display:block;text-align:center;text-decoration:none;width:100%;">Open Full Ops App (PIN / Install PWA)</a>
      </div>
      <div id="dlSignedInBox" style="display:none;padding:12px;background:#f8fafc;border:1px solid var(--border);border-radius:10px;">
        <div style="font-size:0.86rem;margin-bottom:8px;">
          Signed in: <strong id="dlUserEmail">-</strong><br>
          Role: <strong id="dlUserRole" style="color:#0369a1;">-</strong>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <a href="./ops/" class="btn" style="flex:1;text-align:center;text-decoration:none;background:#16a34a;">Open Management &amp; Bill Book</a>
          <button type="button" id="dlLogoutBtn" class="btn btn-outline">Sign Out</button>
        </div>
      </div>
      <p id="dlErr" style="color:#dc2626;font-size:0.8rem;margin:8px 0 0;min-height:16px;"></p>
    </div>
  </div>

  <div class="modal-bg" id="customerModal">
    <div class="modal" style="max-width:540px;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
        <div>
          <h2 style="margin:0;font-size:1.12rem;">Customer Profile &amp; Order Tracker</h2>
          <p style="margin:2px 0 0;font-size:0.78rem;color:var(--muted);">{shop_name} — Manage profile &amp; track live order status</p>
        </div>
        <button class="btn btn-outline" id="closeCustModalBtn" type="button">Close</button>
      </div>
      <div id="custSignedOutBox">
        <button type="button" id="custGoogleBtn" class="acct-google-btn" style="margin-bottom:10px;">
          <svg width="17" height="17" viewBox="0 0 48 48" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.1H42V20H24v8h11.3C33.6 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 8 3l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.6-.4-3.9z"/><path fill="#FF3D00" d="m6.3 14.7 6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 8 3l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2A12 12 0 0 1 24 36c-5.2 0-9.6-3.3-11.3-7.9l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.1H42V20H24v8h11.3a12 12 0 0 1-4.1 5.6l6.2 5.2C36.9 39.3 44 34 44 24c0-1.3-.1-2.6-.4-3.9z"/></svg>
          <span>Continue with Google (Profile &amp; Orders)</span>
        </button>
        <form id="custEmailForm" style="display:flex;flex-direction:column;gap:8px;">
          <input id="custEmailIn" type="email" placeholder="Your Email Address" required />
          <input id="custPassIn" type="password" minlength="6" placeholder="Password (min 6 characters)" required />
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button type="submit" id="custSignInBtn" class="btn" style="flex:1;background:#0284c7;">Sign In</button>
            <button type="button" id="custSignUpBtn" class="btn" style="flex:1;background:#16a34a;">Create Free Account</button>
          </div>
        </form>
      </div>
      <div id="custSignedInBox" style="display:none;">
        <div class="cust-profile-card">
          <div style="display:flex;align-items:center;gap:10px;min-width:0;flex:1;">
            <span class="avatar-circle" id="custModalAvatar" style="width:42px;height:42px;flex:0 0 42px;font-size:1rem;"></span>
            <div style="min-width:0;">
              <div id="custProfName" style="font-weight:800;font-size:0.94rem;color:#0f172a;">Customer Profile</div>
              <div style="font-size:0.78rem;color:var(--muted);word-break:break-all;"><strong id="custUserEmail">-</strong></div>
              <span style="display:inline-block;margin-top:2px;font-size:0.68rem;font-weight:700;background:#dcfce7;color:#166534;padding:1px 8px;border-radius:999px;">Verified Account</span>
            </div>
          </div>
          <button type="button" id="custLogoutBtn" class="btn btn-outline" style="padding:5px 10px;font-size:0.78rem;">Sign Out</button>
        </div>
        <h3 style="margin:0 0 8px;font-size:0.96rem;">My Orders &amp; Live Tracking</h3>
        <div id="custOrdersList"></div>
      </div>
      <p id="custErr" style="color:#dc2626;font-size:0.8rem;margin:8px 0 0;min-height:16px;"></p>
    </div>
  </div>

  <button type="button" class="cmp-tray" id="cmpTrayBtn">⇄ Compare (<span id="cmpCount">0</span>)</button>

  <div class="modal-bg" id="compareModal">
    <div class="modal" style="max-width:740px;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
        <h2 style="margin:0;font-size:1.08rem;">Side-by-Side Product Comparison</h2>
        <div style="display:flex;gap:8px;">
          <button type="button" class="btn btn-outline" id="clearCompareBtn">Clear All</button>
          <button type="button" class="btn btn-outline" id="closeCompareBtn">Close</button>
        </div>
      </div>
      <div id="compareTableWrap"></div>
    </div>
  </div>

  <button type="button" class="ai-fab" id="aiFabBtn" aria-label="Open AI Product Recommender">
    <span class="ai-dot"></span>
    <span>AI Product Advisor</span>
  </button>

  <div class="modal-bg" id="aiAdvisorModal">
    <div class="modal" style="max-width:640px;">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;padding-bottom:10px;border-bottom:1px solid var(--border);">
        <div style="display:flex;align-items:center;gap:10px;">
          <div class="ai-avatar" style="width:36px;height:36px;" aria-hidden="true">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="8" width="18" height="12" rx="3"/><path d="M12 2v6"/><circle cx="9" cy="14" r="1.5" fill="currentColor"/><circle cx="15" cy="14" r="1.5" fill="currentColor"/><path d="M9 17.5h6"/></svg>
          </div>
          <div>
            <h2 style="margin:0;font-size:1.05rem;">SS Smart Tech Advisor (Free 24x7)</h2>
            <p style="margin:2px 0 0;font-size:0.76rem;color:var(--muted);">{shop_name} • Live Catalog + Prepaid UPI &amp; 20km Belsand Delivery</p>
          </div>
        </div>
        <button class="btn btn-outline" id="closeAiModalBtn" type="button">Close</button>
      </div>
      <div class="ai-chips">
        <button type="button" class="ai-chip" onclick="handleAiFlow('cctv')">📷 Shop / Home CCTV</button>
        <button type="button" class="ai-chip" onclick="handleAiFlow('power')">🔋 Inverter &amp; Battery</button>
        <button type="button" class="ai-chip" onclick="handleAiFlow('wifi')">📶 Village SIM / Wi-Fi</button>
        <button type="button" class="ai-chip" onclick="handleAiFlow('smart')">🏠 Smart Home &amp; Lock</button>
        <button type="button" class="ai-chip" onclick="handleAiFlow('appliances')">📺 TV, Cooler, Sofa &amp; Almirah</button>
        <button type="button" class="ai-chip" onclick="handleAiFlow('budget5k')">💸 Under ₹5,000</button>
      </div>
      <div id="aiChatLog" class="ai-chat-log"></div>
      <div id="aiFollowupChips" class="ai-chips"></div>
      <form id="aiPromptForm" class="ai-input-row">
        <input id="aiPromptInput" type="text" placeholder="लिखें: जैसे 'dukan ke liye 4 camera' या 'gaon me sim wifi' या 'inverter battery'..." autocomplete="off" />
        <button type="submit" class="btn" style="background:#0f172a;">Ask AI</button>
      </form>
    </div>
  </div>

  <script type="module">
    import {{ initializeApp }} from "https://www.gstatic.com/firebasejs/11.6.0/firebase-app.js";
    import {{ getFirestore, collection, doc, getDoc, setDoc, onSnapshot, addDoc, query, where, serverTimestamp }} from "https://www.gstatic.com/firebasejs/11.6.0/firebase-firestore.js";
    import {{ getAuth, signInWithPopup, signInWithRedirect, getRedirectResult, GoogleAuthProvider, signInWithEmailAndPassword, createUserWithEmailAndPassword, onAuthStateChanged, signOut }} from "https://www.gstatic.com/firebasejs/11.6.0/firebase-auth.js";

    const STATIC_ITEMS = {items_json};
    let ITEMS = STATIC_ITEMS.map(x => ({{ ...x }}));
    let WA_NUMBER = "{wa_digits}";
    let UPI_ID = "{upi_id}";
    let SHOP_NAME = "{shop_name}";
    let COVERED_PINS = ["843301", "843316", "843325", "843327", "843328", "843329"];
    const STOREFRONT_CFG_KEY = "ss_enterprises_storefront_config_v1";
    const BOOTSTRAP_OWNER_EMAIL = "deepaksoni.ds701@gmail.com";
    const cart = {{}};
    let fbDb = null;
    let fbAuth = null;
    let currentAuthUser = null;
    let custUnsubs = [];
    let custOrdersUid = [];
    let custOrdersEmail = [];
    let PRODUCT_REVIEWS = [];
    const REVIEWS_CACHE_KEY = "ss_enterprises_reviews_v1";
    let revSelectedStar = 5;
    let revSelectedMode = "online_delivery";
    let revActiveSku = "";
    let revMatchedOrderId = "";
    try {{
      const cachedRev = JSON.parse(localStorage.getItem(REVIEWS_CACHE_KEY) || "[]");
      if (Array.isArray(cachedRev)) PRODUCT_REVIEWS = cachedRev;
    }} catch (e) {{}}
    let visitorGeo = {{
      ip: "", city: "", region: "", country: "", postal: "",
      lat: null, lng: null, source: "ip-geo"
    }};

    function applyStorefrontConfig(cfg) {{
      if (!cfg || typeof cfg !== "object") return;
      const setTxt = (id, v) => {{ const el = document.getElementById(id); if (el && v !== undefined && v !== null && String(v).trim() !== "") el.textContent = String(v); }};
      const setLink = (id, url, liId) => {{
        const el = document.getElementById(id);
        const li = liId ? document.getElementById(liId) : null;
        if (!el) return;
        const clean = String(url || "").trim();
        if (clean && !clean.includes("[FILL")) {{
          el.href = clean;
          el.style.display = "";
          if (li) li.style.display = "";
        }} else if (url !== undefined) {{
          el.style.display = "none";
          if (li) li.style.display = "none";
        }}
      }};
      const shop = String(cfg.business_name || "").trim();
      if (shop) {{
        SHOP_NAME = shop;
        document.title = `${{shop}} — Online Store & Catalog`;
        setTxt("heroShopName", shop);
        setTxt("footerShopName", shop);
        const bh = document.getElementById("brandsHeading");
        if (bh) bh.textContent = `Brands Available at ${{shop}}`;
      }}
      if (cfg.address) setTxt("heroShopAddress", cfg.address);
      const gst = String(cfg.gstin || "").trim();
      const hrs = String(cfg.hours || "").trim();
      const sub = String(cfg.heroSubtext || "").trim();
      if (hrs || sub || gst) {{
        const metaParts = [];
        if (hrs) metaParts.push(`Hours: ${{hrs}}`);
        if (sub) metaParts.push(sub.startsWith("Service:") ? sub : `Service: ${{sub}}`);
        if (gst) metaParts.push(`GSTIN: ${{gst}}`);
        if (metaParts.length) setTxt("heroShopMeta", metaParts.join(" \\u2022 "));
      }}
      if (cfg.topBarText) setTxt("topBarMainText", cfg.topBarText);
      if (gst) {{
        setTxt("topBarRightText", `100% Genuine Brand Warranty \\u2022 Official GST Billing (${{gst}}) \\u2022 Prepaid UPI Only`);
        setTxt("footerGstin", gst);
      }}
      if (cfg.promoText) setTxt("promoSubtitleText", cfg.promoText);
      const waRaw = String(cfg.whatsapp || "").trim();
      const waDigitsClean = waRaw.replace(/\\D/g, "");
      const waNorm = waDigitsClean.length === 10 ? "91" + waDigitsClean : waDigitsClean;
      if (waNorm.length >= 10) {{
        WA_NUMBER = waNorm;
        const hWa = document.getElementById("heroWaPill");
        if (hWa) {{ hWa.href = `https://wa.me/${{waNorm}}`; hWa.textContent = `WhatsApp: ${{waRaw}}`; hWa.style.display = ""; }}
        const iWa = document.getElementById("infoWaBtn");
        if (iWa) {{ iWa.href = `https://wa.me/${{waNorm}}`; iWa.style.display = ""; }}
        setTxt("footerWa", `Call / WhatsApp: ${{waRaw}}`);
      }}
      if (hrs) setTxt("footerHours", `Hours: ${{hrs}}`);
      if (cfg.upiId) {{
        UPI_ID = String(cfg.upiId).trim();
        setTxt("upiIdDisplay", UPI_ID);
      }}
      if (cfg.upiQrUrl) {{
        const qr = document.getElementById("upiQrImg");
        if (qr) {{ qr.src = cfg.upiQrUrl; qr.style.display = "block"; }}
      }}
      if (cfg.address || cfg.landmark) {{
        const addrBox = document.getElementById("storeAddressText");
        if (addrBox) addrBox.innerHTML = `${{escHtml(cfg.address || "{address}")}}<br>Landmark: ${{escHtml(cfg.landmark || "Near Belsand Middle School")}}`;
      }}
      if (cfg.coveredPins) {{
        const pinArr = Array.isArray(cfg.coveredPins)
          ? cfg.coveredPins.map(x => String(x).trim()).filter(Boolean)
          : String(cfg.coveredPins).split(/[,\\s]+/).map(x => x.trim()).filter(x => /^\\d{{6}}$/.test(x));
        if (pinArr.length) COVERED_PINS = pinArr;
      }}
      const hoursBox = document.getElementById("storeHoursText");
      if (hoursBox && (hrs || cfg.coveredPins)) {{
        hoursBox.innerHTML = `Monday \\u2013 Sunday: ${{escHtml(hrs || "8:00 AM - 8:00 PM (Daily)")}}<br>Covered PINs (20 km): ${{escHtml(COVERED_PINS.join(", "))}}`;
      }}
      const payBox = document.getElementById("storePaymentText");
      if (payBox && (UPI_ID || gst)) {{
        payBox.innerHTML = `Prepaid Only: UPI (${{escHtml(UPI_ID)}}), QR Scan &amp; Online Transfer<br>Official GSTIN: ${{escHtml(gst || "10CRYPK8054K1Z8")}}`;
      }}
      if (cfg.banners && typeof cfg.banners === "object") {{
        if (cfg.banners.banner1 && document.getElementById("bannerImg1")) document.getElementById("bannerImg1").src = cfg.banners.banner1;
        if (cfg.banners.banner2 && document.getElementById("bannerImg2")) document.getElementById("bannerImg2").src = cfg.banners.banner2;
      }}
      if (cfg.trustCards && typeof cfg.trustCards === "object") {{
        [1, 2, 3, 4].forEach(n => {{
          if (cfg.trustCards[`card${{n}}Title`]) setTxt(`trust${{n}}T`, cfg.trustCards[`card${{n}}Title`]);
          if (cfg.trustCards[`card${{n}}Sub`]) setTxt(`trust${{n}}S`, cfg.trustCards[`card${{n}}Sub`]);
        }});
      }}
      setLink("heroGoogleShopPill", cfg.googleShopUrl);
      setLink("infoGoogleShopBtn", cfg.googleShopUrl);
      setLink("footerGoogleShopLink", cfg.googleShopUrl, "footerGoogleShopLi");
      setLink("infoMapsBtn", cfg.googleMapsUrl);
      setLink("heroJustdialPill", cfg.justdialUrl);
      setLink("infoJustdialBtn", cfg.justdialUrl);
      setLink("footerJustdialLink", cfg.justdialUrl, "footerJustdialLi");
      setLink("infoFbBtn", cfg.facebookUrl);
      setLink("infoIgBtn", cfg.instagramUrl);
      if (cfg.copyrightText) setTxt("footerCopyrightText", cfg.copyrightText);
      const vis = cfg.sectionVisibility || cfg.sections || cfg.visibility;
      if (vis && typeof vis === "object") {{
        const mapIds = {{
          topBar: "secTopStrip",
          banners: "secBanners",
          aiAdvisor: "secAiAdvisor",
          trustStrip: "secTrustStrip",
          showroomDesk: "secShowroomDesk",
          shopPhotos: "secShopPhotos",
          storeInfo: "secStoreInfo",
          siteFooter: "secSiteFooter"
        }};
        Object.entries(mapIds).forEach(([key, domId]) => {{
          if (typeof vis[key] === "boolean") {{
            const sec = document.getElementById(domId);
            if (sec) sec.style.display = vis[key] ? "" : "none";
          }}
        }});
        if (typeof vis.aiAdvisor === "boolean") {{
          const fab = document.getElementById("aiFabBtn");
          if (fab) fab.style.display = vis.aiAdvisor ? "" : "none";
        }}
      }}
    }}

    function loadLocalStorefrontConfig() {{
      try {{
        const raw = localStorage.getItem(STOREFRONT_CFG_KEY);
        if (raw) applyStorefrontConfig(JSON.parse(raw));
      }} catch (e) {{}}
    }}

    function applyLocalPreviewFallback() {{
      try {{
        const raw = localStorage.getItem("ss_enterprises_ops_app_v2");
        if (!raw) return false;
        const parsed = JSON.parse(raw);
        if (!parsed || !Array.isArray(parsed.items)) return false;
        const delSet = new Set(Array.isArray(parsed.deletedSkus) ? parsed.deletedSkus : []);
        const staticBySku = Object.fromEntries(STATIC_ITEMS.map(x => [x["Master SKU"], x]));
        ITEMS = parsed.items
          .filter(v => !v.deleted && !delSet.has(v["Master SKU"]))
          .map(v => {{
            const base = staticBySku[v["Master SKU"]] || {{}};
            return {{
              ...base,
              ...v,
              "Customer Description": (v["Customer Description"] && String(v["Customer Description"]).trim()) ? v["Customer Description"] : (base["Customer Description"] || ""),
              "Image": (v["Image"] && String(v["Image"]).trim()) ? v["Image"] : (base["Image"] || "")
            }};
          }});
        return true;
      }} catch (e) {{
        return false;
      }}
    }}

    loadLocalStorefrontConfig();
    if (applyLocalPreviewFallback()) {{
      // Reflected same-browser Ops App edits immediately until Cloud Firestore overrides
    }}

    window.addEventListener("storage", (ev) => {{
      if (ev.key === STOREFRONT_CFG_KEY) {{
        loadLocalStorefrontConfig();
      }}
      if (ev.key === "ss_enterprises_ops_app_v2" && applyLocalPreviewFallback()) {{
        refreshFilters();
        renderGrid();
      }}
    }});

    try {{
      const fbApp = initializeApp({{
        apiKey: "AIzaSyDSKMVyXhVmJGpDuvwj8F67RmmEWqiZF2M",
        authDomain: "ss-enterprises-belsand.firebaseapp.com",
        projectId: "ss-enterprises-belsand",
        storageBucket: "ss-enterprises-belsand.firebasestorage.app",
        messagingSenderId: "243182282511",
        appId: "1:243182282511:web:1faa3113bc3e7f6d6f407a"
      }});
      const db = getFirestore(fbApp);
      fbDb = db;
      fbAuth = getAuth(fbApp);
      getRedirectResult(fbAuth).catch(() => {{}});
      function stopCustListeners() {{
        custUnsubs.forEach(u => {{ try {{ u(); }} catch (e) {{}} }});
        custUnsubs = [];
        custOrdersUid = [];
        custOrdersEmail = [];
      }}

      function renderCustomerOrders() {{
        const el = document.getElementById("custOrdersList");
        if (!el) return;
        const merged = new Map();
        [...custOrdersUid, ...custOrdersEmail].forEach(o => merged.set(o.id, o));
        const list = Array.from(merged.values()).sort((a, b) => String(b.date || "").localeCompare(String(a.date || "")));
        if (!list.length) {{
          el.innerHTML = `<p style="color:var(--muted);font-size:0.86rem;">No online orders found yet. Add products to cart and submit an order to track it live here!</p>`;
          return;
        }}
        el.innerHTML = list.map(o => {{
          const st = String(o.status || "New Order");
          const isCancelled = st === "Rejected / Cancelled";
          const step1 = true;
          const step2 = ["Paid", "Paid / Confirmed", "Site Survey / Installation", "Installation Scheduled", "Out for Delivery", "Delivered / Sold"].includes(st);
          const step3 = ["Site Survey / Installation", "Installation Scheduled", "Out for Delivery", "Delivered / Sold"].includes(st);
          const step4 = st === "Delivered / Sold";
          const stepsHtml = isCancelled
            ? `<div class="track-step cancelled" style="margin-top:8px;">Order Rejected / Cancelled</div>`
            : `<div class="track-steps">
                <div class="track-step ${{step1 ? "done" : ""}}">1. Ordered</div>
                <div class="track-step ${{step2 ? "done" : ""}}">2. Confirmed</div>
                <div class="track-step ${{step3 ? "done" : ""}}">3. Delivery / Setup</div>
                <div class="track-step ${{step4 ? "done" : ""}}">4. Delivered</div>
              </div>`;
          const rateBtnHtml = step4
            ? `<div style="margin-top:8px;"><button type="button" class="btn" style="padding:5px 10px;font-size:0.74rem;background:#d97706;" onclick="openProductReviews('${{escHtml(o.sku || "")}}')">★ Rate &amp; Review Delivered Item</button></div>`
            : `<div style="margin-top:6px;font-size:0.74rem;color:var(--muted);">★ Rating unlocks once delivery is complete</div>`;
          return `<div class="order-card">
            <div style="display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;">
              <strong>${{o.item}} (x${{o.qty}})</strong>
              <strong>Rs. ${{o.amount || 0}}</strong>
            </div>
            <div style="font-size:0.76rem;color:var(--muted);margin-top:2px;">
              ${{o.trackingCode ? `Track ID: <strong>${{o.trackingCode}}</strong> • ` : ""}}${{o.date || ""}} • ${{o.pay || "UPI"}}${{o.payRef ? " (Ref: " + o.payRef + ")" : ""}}
            </div>
            <div style="margin-top:4px;font-size:0.8rem;">Status: <strong style="color:${{isCancelled ? "#dc2626" : "#0369a1"}};">${{st}}</strong></div>
            ${{stepsHtml}}${{rateBtnHtml}}
          </div>`;
        }}).join("");
      }}

      function startCustomerOrderSync(user) {{
        stopCustListeners();
        if (!user) return;
        custUnsubs.push(onSnapshot(
          query(collection(db, "orders"), where("customerUid", "==", user.uid)),
          (snap) => {{ custOrdersUid = snap.docs.map(d => ({{ id: d.id, ...d.data() }})); renderCustomerOrders(); refreshReviewEligibility(); }},
          () => {{}}
        ));
        if (user.email) {{
          custUnsubs.push(onSnapshot(
            query(collection(db, "orders"), where("customerEmail", "==", user.email.toLowerCase())),
            (snap) => {{ custOrdersEmail = snap.docs.map(d => ({{ id: d.id, ...d.data() }})); renderCustomerOrders(); refreshReviewEligibility(); }},
            () => {{}}
          ));
        }}
      }}

      try {{
        onSnapshot(
          query(collection(db, "product_reviews"), where("hidden", "==", false)),
          (snap) => {{
            PRODUCT_REVIEWS = snap.docs.map(d => ({{ id: d.id, ...d.data() }}))
              .sort((a, b) => ((b.createdAt && b.createdAt.seconds) || 0) - ((a.createdAt && a.createdAt.seconds) || 0));
            try {{ localStorage.setItem(REVIEWS_CACHE_KEY, JSON.stringify(PRODUCT_REVIEWS.slice(0, 200))); }} catch (e) {{}}
            renderGrid();
            renderReviewsWall();
            if (document.getElementById("galleryModal")?.classList.contains("open") && revActiveSku) {{
              renderGalleryReviews(revActiveSku);
            }}
          }},
          () => {{}}
        );
      }} catch (e) {{}}

      window.submitVerifiedProductReview = async function() {{
        const msgEl = document.getElementById("revSubmitMsg");
        const btn = document.getElementById("revSubmitBtn");
        const setMsg = (txt, ok = false) => {{
          if (!msgEl) return;
          msgEl.style.color = ok ? "#16a34a" : "#dc2626";
          msgEl.textContent = txt;
        }};
        if (!fbDb || !currentAuthUser) {{
          setMsg("Please sign in with Google above before submitting a rating.");
          return;
        }}
        const sku = document.getElementById("revSkuSelect")?.value || revActiveSku;
        const item = ITEMS.find(x => x["Master SKU"] === sku);
        if (!sku || !item) {{
          setMsg("Please choose a valid product.");
          return;
        }}
        const reviewerName = (document.getElementById("revNameIn")?.value || currentAuthUser.displayName || "Customer").trim().slice(0, 100);
        const area = (document.getElementById("revAreaIn")?.value || visitorGeo.city || "Belsand").trim().slice(0, 100);
        const comment = (document.getElementById("revCommentIn")?.value || "").trim().slice(0, 1000);
        if (!reviewerName) {{
          setMsg("Please enter your name.");
          return;
        }}
        const visitCode = (document.getElementById("revVisitCodeIn")?.value || "").trim().slice(0, 20);
        const payload = {{
          sku: String(sku).slice(0, 40),
          itemName: String(item["Item Name"] || sku).slice(0, 150),
          rating: parseInt(revSelectedStar || 5, 10),
          comment,
          reviewerName,
          area,
          verificationType: revSelectedMode,
          customerUid: currentAuthUser.uid,
          hidden: false,
          createdAt: serverTimestamp(),
          updatedAt: serverTimestamp()
        }};
        if (revSelectedMode === "online_delivery") {{
          if (!revMatchedOrderId) {{
            setMsg("Delivered online order not found yet. Rating unlocks after delivery, or use Belsand Shop Visit code.");
            return;
          }}
          payload.orderId = revMatchedOrderId;
        }} else {{
          if (visitCode.length < 4) {{
            setMsg("Please enter the Showroom Visit Code from Belsand counter.");
            return;
          }}
          payload.visitCode = visitCode;
        }}
        if (btn) btn.disabled = true;
        try {{
          setMsg("Verifying and saving rating...", true);
          await addDoc(collection(fbDb, "product_reviews"), payload);
          document.getElementById("revCommentIn").value = "";
          setMsg("Thank you! Your verified review is now live.", true);
        }} catch (err) {{
          const m = String(err && err.message ? err.message : err);
          if (m.toLowerCase().includes("permission")) {{
            setMsg(revSelectedMode === "shop_visit"
              ? "Invalid Showroom Visit Code. Ask SS Enterprises Belsand shop counter for the valid code."
              : "Verification failed: order must be marked 'Delivered / Sold' to this Google account.");
          }} else {{
            setMsg("Could not submit review: " + m);
          }}
        }} finally {{
          if (btn) btn.disabled = false;
        }}
      }};

      onAuthStateChanged(fbAuth, async (user) => {{
        currentAuthUser = user || null;
        const openBtn = document.getElementById("dealerLoginOpenBtn");
        const opsPill = document.getElementById("dealerOpsLinkPill");
        const outBox = document.getElementById("dlSignedOutBox");
        const inBox = document.getElementById("dlSignedInBox");
        const errEl = document.getElementById("dlErr");
        const custBtn = document.getElementById("custLoginOpenBtn");
        const custOut = document.getElementById("custSignedOutBox");
        const custIn = document.getElementById("custSignedInBox");
        const custEmailEl = document.getElementById("custUserEmail");
        const custProfNameEl = document.getElementById("custProfName");
        const cartCustEl = document.getElementById("cartCustStatus");
        const acctOut = document.getElementById("acctSignedOutView");
        const acctIn = document.getElementById("acctSignedInView");
        const hdrLabel = document.getElementById("hdrAccountLabel");
        const hdrAv = document.getElementById("hdrAvatarCircle");
        const ddAv = document.getElementById("ddAvatarCircle");
        const custAv = document.getElementById("custModalAvatar");
        const ddName = document.getElementById("ddUserName");
        const ddEmail = document.getElementById("ddUserEmail");
        const ddRoleBadge = document.getElementById("ddRoleBadge");

        const renderAvatarInto = (el, u) => {{
          if (!el) return;
          if (!u) {{
            el.innerHTML = `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>`;
            return;
          }}
          if (u.photoURL) {{
            el.innerHTML = `<img src="${{escHtml(u.photoURL)}}" alt="Profile" referrerpolicy="no-referrer" />`;
          }} else {{
            const ch = String(u.displayName || u.email || "U").trim().charAt(0).toUpperCase();
            el.textContent = ch || "U";
          }}
        }};

        if (!user) {{
          stopCustListeners();
          if (openBtn) openBtn.innerHTML = `<span>🔐 Dealer / Manager / Staff Portal</span><span>›</span>`;
          if (opsPill) opsPill.style.display = "none";
          if (outBox) outBox.style.display = "";
          if (inBox) inBox.style.display = "none";
          if (acctOut) acctOut.style.display = "flex";
          if (acctIn) acctIn.style.display = "none";
          if (hdrLabel) hdrLabel.textContent = "Login";
          renderAvatarInto(hdrAv, null);
          renderAvatarInto(ddAv, null);
          renderAvatarInto(custAv, null);
          if (custOut) custOut.style.display = "";
          if (custIn) custIn.style.display = "none";
          if (cartCustEl) cartCustEl.textContent = "Tip: Log in via the top-right Profile icon to track your order live!";
          renderCustomerOrders();
          refreshReviewEligibility();
          return;
        }}
        const firstName = String(user.displayName || user.email || "Account").split(/[@\\s]+/)[0].slice(0, 12);
        if (hdrLabel) hdrLabel.textContent = firstName;
        renderAvatarInto(hdrAv, user);
        renderAvatarInto(ddAv, user);
        renderAvatarInto(custAv, user);
        if (acctOut) acctOut.style.display = "none";
        if (acctIn) acctIn.style.display = "flex";
        if (ddName) ddName.textContent = user.displayName || "Customer";
        if (ddEmail) ddEmail.textContent = user.email || user.uid;
        if (ddRoleBadge) ddRoleBadge.textContent = "Customer Profile";
        if (custProfNameEl) custProfNameEl.textContent = user.displayName || "Customer Profile";
        if (custBtn) custBtn.innerHTML = `<span>📦 My Orders (Track)</span><span>›</span>`;
        if (custOut) custOut.style.display = "none";
        if (custIn) custIn.style.display = "block";
        if (custEmailEl) custEmailEl.textContent = user.email || user.uid;
        if (cartCustEl) cartCustEl.textContent = `Logged in as ${{user.email || user.displayName}} — order saves automatically to My Orders!`;
        const nameIn = document.getElementById("custName");
        if (nameIn && !nameIn.value.trim() && user.displayName) nameIn.value = user.displayName;
        refreshReviewEligibility();
        startCustomerOrderSync(user);

        try {{
          const roleRef = doc(db, "roles", user.uid);
          let roleSnap = await getDoc(roleRef);
          if (!roleSnap.exists() && user.email === BOOTSTRAP_OWNER_EMAIL && user.emailVerified) {{
            await setDoc(roleRef, {{ role: "owner", email: user.email, name: (user.displayName || "Owner").slice(0, 100) }});
            roleSnap = await getDoc(roleRef);
          }}
          if (!roleSnap.exists()) {{
            if (openBtn) openBtn.innerHTML = `<span>🔐 Dealer / Manager / Staff Portal</span><span>›</span>`;
            if (opsPill) opsPill.style.display = "none";
            if (outBox) outBox.style.display = "";
            if (inBox) inBox.style.display = "none";
            if (errEl) errEl.textContent = "Currently signed in as Customer (" + (user.email || user.uid) + "). Only Owner-approved accounts in Team & PINs can open Ops Dashboard.";
            return;
          }}
          const roleName = String(roleSnap.data().role || "staff").toUpperCase();
          if (openBtn) openBtn.innerHTML = `<span>🔐 Dealer Role: ${{roleName}}</span><span>›</span>`;
          if (ddRoleBadge) ddRoleBadge.textContent = `${{roleName}} ACCESS`;
          if (opsPill) opsPill.style.display = "flex";
          if (document.getElementById("dlUserEmail")) document.getElementById("dlUserEmail").textContent = user.email || user.uid;
          if (document.getElementById("dlUserRole")) document.getElementById("dlUserRole").textContent = roleName;
          if (outBox) outBox.style.display = "none";
          if (inBox) inBox.style.display = "block";
          if (errEl) errEl.textContent = "";
        }} catch (err) {{
          if (errEl) errEl.textContent = err.message;
        }}
      }});
      onSnapshot(collection(db, "inventory"), (snap) => {{
        if (snap.empty) {{
          if (applyLocalPreviewFallback()) {{
            refreshFilters();
            renderGrid();
          }}
          return;
        }}
        const bySku = Object.fromEntries(STATIC_ITEMS.map(x => [x["Master SKU"], {{ ...x }}]));
        snap.docs.forEach(d => {{
          const v = d.data();
          const base = bySku[v.sku] || {{}};
          bySku[v.sku] = {{
            ...base,
            "Master SKU": v.sku,
            "Item Name": v.name || base["Item Name"] || v.sku,
            "Brand": v.brand || base["Brand"] || "",
            "Category": v.category || base["Category"] || "",
            "Customer Description": (v.description && String(v.description).trim()) ? v.description : (base["Customer Description"] || `${{v.brand || ""}} ${{v.category || ""}} — Brand Warranty & Prepaid UPI`.trim()),
            "MRP": v.mrp ?? base["MRP"] ?? 0,
            "Discount %": v.discountPct ?? base["Discount %"] ?? 0,
            "Selling Price": v.sellingPrice ?? base["Selling Price"] ?? 0,
            "Stock Qty": v.stockQty ?? base["Stock Qty"] ?? 0,
            "Image": (v.imageUrl && v.imageUrl.trim()) ? v.imageUrl : (base["Image"] || "")
          }};
        }});
        snap.docs.forEach(d => {{
          if (d.data()?.deleted === true) delete bySku[d.data().sku || d.id];
        }});
        ITEMS = Object.values(bySku).sort((a, b) => a["Master SKU"].localeCompare(b["Master SKU"]));
        refreshFilters();
        renderGrid();
      }}, () => {{}});
      onSnapshot(doc(db, "settings", "storefront_config"), (snap) => {{
        if (snap.exists()) applyStorefrontConfig(snap.data());
      }}, () => {{}});
    }} catch (e) {{}}

    const catFilter = document.getElementById("catFilter");
    const brandFilter = document.getElementById("brandFilter");
    const searchBox = document.getElementById("searchBox");
    const grid = document.getElementById("grid");

    function refreshFilters() {{
      const prevCat = catFilter.value;
      const prevBrand = brandFilter.value;
      catFilter.innerHTML = `<option value="">All Categories</option>`;
      brandFilter.innerHTML = `<option value="">All Brands</option>`;
      [...new Set(ITEMS.map(i => i.Category))].forEach(c => {{
        const o = document.createElement("option"); o.value = c; o.textContent = c; catFilter.appendChild(o);
      }});
      [...new Set(ITEMS.map(i => i.Brand))].forEach(b => {{
        const o = document.createElement("option"); o.value = b; o.textContent = b; brandFilter.appendChild(o);
      }});
      catFilter.value = prevCat;
      brandFilter.value = prevBrand;
    }}
    refreshFilters();

    function getGalleryList(item) {{
      const list = [];
      if (item.Image && String(item.Image).trim()) list.push(String(item.Image).trim());
      if (item.Gallery && String(item.Gallery).trim()) {{
        String(item.Gallery).split("|").forEach(u => {{
          const s = u.trim();
          if (s && !list.includes(s)) list.push(s);
        }});
      }}
      return list;
    }}

    function getCatVisual(cat) {{
      const s = String(cat || "").toLowerCase();
      if (!s) return {{ label: "All Products", short: "All", svg: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>` }};
      if (s.includes("security") || s.includes("cctv")) return {{ label: "CCTV & Security", short: "CCTV", svg: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 10l12-5 6 4-10 6z"/><path d="M7 15v5h5"/><circle cx="14" cy="9" r="1"/></svg>` }};
      if (s.includes("power") || s.includes("appliances")) return {{ label: "Inverter, TV & Coolers", short: "Power & TV", svg: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="6" width="16" height="12" rx="2"/><path d="M13 9l-3 4h4l-2 3"/></svg>` }};
      if (s.includes("network") || s.includes("internet")) return {{ label: "Wi-Fi & SIM Routers", short: "Wi-Fi", svg: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 12.55a11 11 0 0 1 14.08 0"/><path d="M8.53 16.11a6 6 0 0 1 6.95 0"/><circle cx="12" cy="19" r="1" fill="currentColor"/></svg>` }};
      if (s.includes("smart")) return {{ label: "Smart Home", short: "Smart Home", svg: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 10.5L12 3l9 7.5V20a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1z"/><circle cx="12" cy="14" r="2.5"/></svg>` }};
      if (s.includes("furniture") || s.includes("almirah")) return {{ label: "Sofa & Almirah", short: "Furniture", svg: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 11V8a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v3"/><path d="M2 12a2 2 0 0 1 2 2v3h16v-3a2 2 0 0 1 4 0v5H2v-5z"/></svg>` }};
      return {{ label: cat, short: cat.split(" ")[0], svg: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/><path d="M2 12l10 5 10-5"/></svg>` }};
    }}

    function renderCatChips() {{
      const wrap = document.getElementById("catChips");
      if (!wrap) return;
      const activeCat = catFilter.value;
      const counts = {{}};
      ITEMS.forEach(i => {{ if (i.Category) counts[i.Category] = (counts[i.Category] || 0) + 1; }});
      const cats = ["", ...Object.keys(counts)];
      wrap.innerHTML = `<div class="side-cat-title">Categories</div>` + cats.map(c => {{
        const vis = getCatVisual(c);
        const cnt = c ? counts[c] : ITEMS.length;
        return `<button type="button" class="rail-cat-btn ${{activeCat === c ? "active" : ""}}" title="${{escHtml(vis.label)}}" onclick="selectCatChip('${{c.replace(/'/g, "\\'")}}')">
          <span class="rail-ic">${{vis.svg}}</span>
          <span class="rail-txt">
            <span class="rail-name">${{escHtml(c ? vis.short : "All")}}</span>
            <span class="rail-cnt">${{cnt}} items</span>
          </span>
        </button>`;
      }}).join("");
    }}

    window.selectCatChip = function(cat) {{
      catFilter.value = cat;
      renderCatChips();
      renderGrid();
    }};

    function formatPriceHtml(item) {{
      const p = Number(item["Selling Price"] || 0);
      const mrp = Number(item["MRP"] || 0);
      const disc = Number(item["Discount %"] || 0);
      if (p <= 0) return `<div class="price-row"><span class="ask-badge">Ask Rate on WhatsApp</span></div>`;
      const mrpHtml = mrp > p ? `<span class="mrp">₹${{mrp}}</span>` : "";
      const offLine = disc > 0 ? `<div class="off-line">${{disc}}% OFF</div>` : `<div class="off-line" style="color:#0369a1;">Verified Store Price</div>`;
      return `<div class="price-row"><span class="price-pill">₹${{p}}</span>${{mrpHtml}}</div>${{offLine}}`;
    }}

    function formatPrice(item) {{
      const p = Number(item["Selling Price"] || 0);
      return p > 0 ? `Rs. ${{p}}` : "Price Blank (Ask Rate on WhatsApp)";
    }}

    const urlSku = new URLSearchParams(location.search).get("sku") || "";
    let quickMode = "all";
    let sortMode = "default";
    const compareSet = new Set();

    window.setQuickMode = function(mode, btn) {{
      quickMode = mode;
      document.querySelectorAll("#quickFilters .chip").forEach(b => b.classList.toggle("active", b === btn));
      renderGrid();
    }};

    window.setSortMode = function(mode, btn) {{
      sortMode = mode;
      document.querySelectorAll(".sort-tab").forEach(b => b.classList.toggle("active", b === btn));
      renderGrid();
    }};

    window.toggleCompare = function(sku) {{
      if (compareSet.has(sku)) {{
        compareSet.delete(sku);
      }} else {{
        if (compareSet.size >= 3) {{
          alert("You can compare up to 3 products at a time.");
          return;
        }}
        compareSet.add(sku);
      }}
      const tray = document.getElementById("cmpTrayBtn");
      const cnt = document.getElementById("cmpCount");
      if (cnt) cnt.textContent = String(compareSet.size);
      if (tray) tray.classList.toggle("show", compareSet.size > 0);
      renderGrid();
    }};

    function renderCompareModal() {{
      const wrap = document.getElementById("compareTableWrap");
      const list = [...compareSet].map(s => ITEMS.find(x => x["Master SKU"] === s)).filter(Boolean);
      if (!list.length) {{
        wrap.innerHTML = `<p style="color:var(--muted);">Select up to 3 items using the ⇄ Compare button on product cards.</p>`;
        return;
      }}
      wrap.innerHTML = `<div style="overflow-x:auto;"><table class="cmp-table">
        <tr><th>Product</th>${{list.map(i => `<td><strong>${{escHtml(i["Item Name"])}}</strong><br><small style="color:var(--muted);">${{i["Master SKU"]}}</small></td>`).join("")}}</tr>
        <tr><th>Brand</th>${{list.map(i => `<td>${{escHtml(i.Brand)}}</td>`).join("")}}</tr>
        <tr><th>Category</th>${{list.map(i => `<td>${{escHtml(i.Category)}}</td>`).join("")}}</tr>
        <tr><th>Price</th>${{list.map(i => `<td>${{formatPriceHtml(i)}}</td>`).join("")}}</tr>
        <tr><th>Installation</th>${{list.map(i => `<td>${{i["Installation Available"] === "Yes" ? "Available locally" : "Self / Store Guidance"}}</td>`).join("")}}</tr>
        <tr><th>Details</th>${{list.map(i => `<td>${{escHtml(i["Customer Description"])}}</td>`).join("")}}</tr>
        <tr><th>Action</th>${{list.map(i => `<td><button type="button" class="btn" style="padding:5px 9px;font-size:0.75rem;" onclick="addToCart('${{i["Master SKU"]}}')">+ Add to Cart</button></td>`).join("")}}</tr>
      </table></div>`;
    }}

    function renderGrid() {{
      renderCatChips();
      const q = searchBox.value.trim().toLowerCase();
      const cat = catFilter.value;
      const brand = brandFilter.value;
      let filtered = ITEMS.filter(i => {{
        if (cat && i.Category !== cat) return false;
        if (brand && i.Brand !== brand) return false;
        if (q && !(i["Item Name"] + " " + i.Brand + " " + i.Category + " " + i["Master SKU"] + " " + i["Customer Description"]).toLowerCase().includes(q)) return false;
        const p = Number(i["Selling Price"] || 0);
        if (quickMode === "u2k" && !(p > 0 && p <= 2000)) return false;
        if (quickMode === "2k5k" && !(p >= 2000 && p <= 5000)) return false;
        if (quickMode === "5k15k" && !(p >= 5000 && p <= 15000)) return false;
        if (quickMode === "15kplus" && !(p >= 15000)) return false;
        if (quickMode === "install" && i["Installation Available"] !== "Yes") return false;
        if (quickMode === "priced" && !(p > 0)) return false;
        return true;
      }});
      if (sortMode === "price_asc") {{
        filtered = [...filtered].sort((a, b) => (Number(a["Selling Price"] || 0) || 9e9) - (Number(b["Selling Price"] || 0) || 9e9));
      }} else if (sortMode === "price_desc") {{
        filtered = [...filtered].sort((a, b) => Number(b["Selling Price"] || 0) - Number(a["Selling Price"] || 0));
      }} else if (sortMode === "disc_desc") {{
        filtered = [...filtered].sort((a, b) => Number(b["Discount %"] || 0) - Number(a["Discount %"] || 0));
      }}
      document.getElementById("countText").textContent = `Showing ${{filtered.length}} of ${{ITEMS.length}} products`;
      grid.innerHTML = filtered.map(i => {{
        const sku = i["Master SKU"];
        const qty = cart[sku] || 0;
        const gal = getGalleryList(i);
        const disc = Number(i["Discount %"] || 0);
        const badgeTl = i["Installation Available"] === "Yes" ? `<span class="card-badge-tl">Local Install</span>` : `<span class="card-badge-tl">Warranty</span>`;
        const badgeTr = disc > 0 ? `<span class="card-badge-tr">-${{disc}}%</span>` : "";
        const cartCtrlHtml = qty > 0
          ? `<div class="card-qty-float" onclick="event.stopPropagation()"><button type="button" onclick="changeQty('${{sku}}', -1)">-</button><span>${{qty}}</span><button type="button" onclick="changeQty('${{sku}}', 1)">+</button></div>`
          : `<button type="button" class="card-add-float" onclick="event.stopPropagation(); addToCart('${{sku}}')">+ ADD</button>`;
        const imgHtml = gal.length
          ? `<div class="thumb-wrap" onclick="openGallery('${{sku}}')"><img src="${{gal[0]}}" alt="${{escHtml(i["Item Name"])}}" loading="lazy" />${{badgeTl}}${{badgeTr}}${{gal.length > 1 ? `<span class="gal-badge">+${{gal.length}}</span>` : ""}}${{cartCtrlHtml}}</div>`
          : `<div class="thumb-wrap" onclick="openGallery('${{sku}}')"><span style="font-size:0.75rem;color:var(--muted);">No Photo</span>${{cartCtrlHtml}}</div>`;
        const cmpActive = compareSet.has(sku) ? "active" : "";
        const rs = getProductRatingSummary(sku);
        const ratingBarHtml = rs.count > 0
          ? `<button type="button" class="card-rating-bar" onclick="event.stopPropagation(); openProductReviews('${{sku}}')">${{renderStarsText(rs.avg)}}<span>${{rs.avg.toFixed(1)}} (${{formatReviewCount(rs.count)}})</span></button>`
          : `<button type="button" class="card-rating-bar unrated" onclick="event.stopPropagation(); openProductReviews('${{sku}}')">${{renderStarsText(0)}}<span>0 &bull; Rate</span></button>`;
        const waIconSvg = `<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.33.16 11.9c0 2.1.55 4.15 1.6 5.95L0 24l6.33-1.66a11.86 11.86 0 0 0 5.73 1.46h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.42zM12.07 21.8h-.01a9.9 9.9 0 0 1-5.05-1.38l-.36-.22-3.76.99 1-3.66-.24-.38a9.87 9.87 0 0 1-1.51-5.25c0-5.46 4.44-9.9 9.91-9.9 2.64 0 5.13 1.03 7 2.9a9.84 9.84 0 0 1 2.9 7c0 5.46-4.44 9.9-9.88 9.9zm5.43-7.42c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.17-.17.2-.35.22-.65.07-.3-.15-1.26-.46-2.4-1.48-.89-.79-1.48-1.77-1.66-2.07-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.02-.52-.08-.15-.67-1.62-.92-2.22-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.22 3.08.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.22 1.36.19 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.3.17-1.42-.07-.12-.27-.2-.57-.35z"/></svg>`;
        return `<article class="card ${{urlSku === sku ? "sku-focus" : ""}}" id="card-${{sku}}">
          ${{imgHtml}}
          ${{ratingBarHtml}}
          ${{formatPriceHtml(i)}}
          <div class="meta-row"><span>${{sku}}</span><span class="brand-tag">${{escHtml(i.Brand)}}</span></div>
          <h2>${{escHtml(i["Item Name"])}}</h2>
          <p>${{escHtml(i["Customer Description"])}}</p>
          <div class="card-cue">
            <span>48h Delivery &bull; GST Bill</span>
            <button type="button" class="cmp-btn ${{cmpActive}}" onclick="toggleCompare('${{sku}}')">${{cmpActive ? "✓ Compared" : "⇄ Compare"}}</button>
          </div>
          <div class="card-foot">
            <button class="btn" title="Chat &amp; Order on WhatsApp" style="padding:6px 8px;font-size:0.75rem;background:#25D366;color:#fff;display:inline-flex;align-items:center;gap:4px;flex:1;" onclick="quickWaOrder('${{sku}}')">${{waIconSvg}}<span>Ask</span></button>
            <button class="btn" style="padding:6px 8px;font-size:0.75rem;flex:1;" onclick="openGallery('${{sku}}')">Details</button>
          </div>
        </article>`;
      }}).join("");
    }}

    window.openGallery = function(sku) {{
      const item = ITEMS.find(x => x["Master SKU"] === sku);
      if (!item) return;
      const gal = getGalleryList(item);
      document.getElementById("galMeta").textContent = `${{sku}} • ${{item.Brand || "-"}} • ${{item.Category || "-"}}`;
      document.getElementById("galTitle").textContent = item["Item Name"];
      document.getElementById("galDesc").textContent = item["Customer Description"] || "";
      document.getElementById("galPrice").innerHTML = formatPriceHtml(item);
      const mainImg = document.getElementById("galMainImg");
      mainImg.src = gal[0] || "";
      const thumbsEl = document.getElementById("galThumbs");
      thumbsEl.innerHTML = gal.map((src, idx) =>
        `<img src="${{src}}" class="${{idx === 0 ? "active" : ""}}" onclick="setGalPhoto('${{src}}', this)" alt="Photo ${{idx + 1}}" />`
      ).join("");
      revActiveSku = sku;
      document.getElementById("galWaBtn").onclick = () => quickWaOrder(sku);
      document.getElementById("galRateBtn").onclick = () => openProductReviews(sku);
      document.getElementById("galAddBtn").onclick = () => {{ addToCart(sku); document.getElementById("galleryModal").classList.remove("open"); }};
      renderGalleryReviews(sku);
      document.getElementById("galleryModal").classList.add("open");
    }};

    window.setGalPhoto = function(src, el) {{
      document.getElementById("galMainImg").src = src;
      document.querySelectorAll("#galThumbs img").forEach(im => im.classList.toggle("active", im === el));
    }};

    document.getElementById("closeGalBtn").addEventListener("click", () => {{
      document.getElementById("galleryModal").classList.remove("open");
    }});

    window.addToCart = function(sku) {{
      cart[sku] = (cart[sku] || 0) + 1;
      updateCartBar();
      renderGrid();
    }};

    window.changeQty = function(sku, delta) {{
      const next = (cart[sku] || 0) + delta;
      if (next <= 0) delete cart[sku];
      else cart[sku] = next;
      updateCartBar();
      renderCartModal();
      renderGrid();
    }};

    function updateCartBar() {{
      const entries = Object.entries(cart);
      const count = entries.reduce((sum, [, q]) => sum + q, 0);
      let total = 0;
      let hasQuotes = false;
      entries.forEach(([sku, q]) => {{
        const item = ITEMS.find(x => x["Master SKU"] === sku);
        const price = item ? Number(item["Selling Price"] || 0) : 0;
        if (price > 0) total += price * q;
        else hasQuotes = true;
      }});
      document.getElementById("cartCount").textContent = `${{count}} item${{count === 1 ? "" : "s"}}`;
      document.getElementById("cartTotal").textContent = count === 0 ? "" : (total > 0 ? `Est. Rs. ${{total}}${{hasQuotes ? " + quote items" : ""}}` : "Quote on WhatsApp");
    }}

    function renderCartModal() {{
      const container = document.getElementById("cartItems");
      const entries = Object.entries(cart);
      if (!entries.length) {{
        container.innerHTML = `<p style="color:var(--muted);font-size:0.9rem;">Your cart is empty. Add products from the catalog first.</p>`;
        return;
      }}
      let estTotal = 0;
      container.innerHTML = entries.map(([sku, q]) => {{
        const item = ITEMS.find(x => x["Master SKU"] === sku);
        estTotal += (item ? Number(item["Selling Price"] || 0) : 0) * q;
        return `<div class="cart-item">
          <div><strong>${{item["Item Name"]}}</strong><br><small style="color:var(--muted);">${{sku}} • ${{formatPrice(item)}}</small></div>
          <div class="qty-ctrl">
            <button onclick="changeQty('${{sku}}', -1)">-</button>
            <span>${{q}}</span>
            <button onclick="changeQty('${{sku}}', 1)">+</button>
          </div>
        </div>`;
      }}).join("");
      const totalEl = document.getElementById("upiPayTotal");
      if (totalEl) totalEl.textContent = estTotal > 0 ? `Payable: Rs. ${{estTotal}}` : "Payable: Enter Amount in UPI App";
      const upiLink = document.getElementById("upiDeepLink");
      if (upiLink && UPI_ID) {{
        const amtParam = estTotal > 0 ? `&am=${{estTotal}}` : "";
        upiLink.href = `upi://pay?pa=${{encodeURIComponent(UPI_ID)}}&pn=${{encodeURIComponent(SHOP_NAME)}}${{amtParam}}&cu=INR`;
      }}
    }}

    function buildOrderMessage(isPaymentShare = false) {{
      const entries = Object.entries(cart);
      const name = document.getElementById("custName").value.trim() || "Customer";
      const area = document.getElementById("custArea").value.trim() || "Belsand";
      const pay = document.getElementById("payMode").value;
      const payRef = document.getElementById("payRef").value.trim() || "Attaching payment screenshot on WhatsApp";
      let estTotal = 0;
      const itemLines = [];
      entries.forEach(([sku, q]) => {{
        const item = ITEMS.find(x => x["Master SKU"] === sku);
        if (!item) return;
        const p = Number(item["Selling Price"] || 0);
        estTotal += p * q;
        itemLines.push(`- ${{item["Item Name"]}} (${{sku}}) x ${{q}}${{p > 0 ? " = Rs. " + (p * q) : ""}}`);
      }});
      if (!entries.length && !isPaymentShare) return "";
      const lines = [
        isPaymentShare
          ? `Hello ${{SHOP_NAME}}, I am sharing my Prepaid UPI Payment & Order details:`
          : `Hello ${{SHOP_NAME}}, I want to place a Prepaid order:`,
        `Name: ${{name}}`,
        `Area: ${{area}}`,
        ...(visitorGeo.lat != null && visitorGeo.lng != null ? [`GPS Map: https://maps.google.com/?q=${{visitorGeo.lat}},${{visitorGeo.lng}}`] : []),
        ...(visitorGeo.city ? [`Geo City/IP: ${{visitorGeo.city}}, ${{visitorGeo.region || ""}} (${{visitorGeo.ip || "-"}})`] : []),
        `Payment Mode: ${{pay}}`,
        `UPI ID: ${{UPI_ID || "-"}}`,
        `Total Payable: ${{estTotal > 0 ? "Rs. " + estTotal : "Direct Payment / Enquiry"}}`,
        `Payment Ref / UTR: ${{payRef}}`
      ];
      if (itemLines.length) {{
        lines.push("", "Items:", ...itemLines);
      }}
      return lines.join("\\n");
    }}

    async function syncVisitorGeo(action = "visit", sku = "") {{
      const payload = {{
        date: new Date().toISOString().slice(0, 10),
        ip: String(visitorGeo.ip || "").slice(0, 64),
        city: String(visitorGeo.city || "").slice(0, 100),
        region: String(visitorGeo.region || "").slice(0, 100),
        country: String(visitorGeo.country || "").slice(0, 100),
        postal: String(visitorGeo.postal || "").slice(0, 20),
        source: String(visitorGeo.source || "ip-geo").slice(0, 40),
        action: String(action || "visit").slice(0, 80),
        sku: String(sku || "").slice(0, 40),
        userAgent: String(navigator.userAgent || "").slice(0, 180)
      }};
      if (typeof visitorGeo.lat === "number" && typeof visitorGeo.lng === "number") {{
        payload.lat = visitorGeo.lat;
        payload.lng = visitorGeo.lng;
      }}
      try {{
        const prev = JSON.parse(localStorage.getItem("ss_enterprises_visitors_v1") || "[]");
        prev.unshift({{ ...payload, createdAtIso: new Date().toISOString() }});
        localStorage.setItem("ss_enterprises_visitors_v1", JSON.stringify(prev.slice(0, 50)));
      }} catch (e) {{}}
      if (fbDb) {{
        try {{
          await addDoc(collection(fbDb, "visitor_logs"), {{ ...payload, createdAt: serverTimestamp() }});
        }} catch (e) {{}}
      }}
    }}

    async function initGeoSync() {{
      const badge = document.getElementById("geoBadge");
      try {{
        let data = null;
        try {{
          const r = await fetch("https://ipwho.is/");
          const j = await r.json();
          if (j && j.success !== false) data = j;
        }} catch (e) {{}}
        if (!data) {{
          const r2 = await fetch("https://get.geojs.io/v1/ip/geo.json");
          data = await r2.json();
        }}
        if (data) {{
          visitorGeo.ip = data.ip || "";
          visitorGeo.city = data.city || "";
          visitorGeo.region = data.region || "";
          visitorGeo.country = data.country || "";
          visitorGeo.postal = data.postal || "";
          visitorGeo.lat = typeof data.latitude === "number" ? data.latitude : (data.latitude ? Number(data.latitude) : null);
          visitorGeo.lng = typeof data.longitude === "number" ? data.longitude : (data.longitude ? Number(data.longitude) : null);
          const areaLabel = [visitorGeo.city, visitorGeo.region, visitorGeo.postal].filter(Boolean).join(", ");
          if (badge) badge.textContent = areaLabel ? `Area: ${{areaLabel}}` : "Location synced";
          const areaIn = document.getElementById("custArea");
          if (areaIn && !areaIn.value.trim() && areaLabel) areaIn.value = areaLabel;
          if (!sessionStorage.getItem("sse_geo_logged")) {{
            sessionStorage.setItem("sse_geo_logged", "1");
            syncVisitorGeo("visit", "");
          }}
        }}
      }} catch (e) {{
        if (badge) badge.textContent = "Service: Belsand, Sitamarhi";
      }}
    }}

    document.getElementById("gpsDetectBtn").addEventListener("click", () => {{
      const badge = document.getElementById("geoBadge");
      if (!navigator.geolocation) {{
        if (badge) badge.textContent = "GPS not supported on this browser";
        return;
      }}
      if (badge) badge.textContent = "Getting exact GPS...";
      navigator.geolocation.getCurrentPosition(
        (pos) => {{
          visitorGeo.lat = Math.round(pos.coords.latitude * 100000) / 100000;
          visitorGeo.lng = Math.round(pos.coords.longitude * 100000) / 100000;
          visitorGeo.source = "browser-gps";
          const gpsStr = `GPS: ${{visitorGeo.lat}}, ${{visitorGeo.lng}}`;
          if (badge) badge.textContent = `${{visitorGeo.city ? visitorGeo.city + " • " : ""}}${{gpsStr}}`;
          const areaIn = document.getElementById("custArea");
          if (areaIn && !areaIn.value.includes("GPS")) {{
            areaIn.value = (areaIn.value.trim() ? areaIn.value.trim() + " | " : "") + gpsStr;
          }}
          syncVisitorGeo("gps_shared", "");
        }},
        () => {{
          if (badge) badge.textContent = visitorGeo.city ? `Area: ${{visitorGeo.city}} (GPS denied)` : "GPS permission denied";
        }},
        {{ enableHighAccuracy: true, timeout: 8000 }}
      );
    }});

    initGeoSync();

    function openWhatsAppMsg(msg) {{
      if (!WA_NUMBER) {{
        document.getElementById("orderHint").textContent = "WhatsApp number is not configured yet. Use Copy Summary.";
        return;
      }}
      window.open(`https://wa.me/${{WA_NUMBER}}?text=${{encodeURIComponent(msg)}}`, "_blank", "noopener");
    }}

    window.quickWaOrder = function(sku) {{
      const item = ITEMS.find(x => x["Master SKU"] === sku);
      if (!item) return;
      const priceStr = formatPrice(item);
      const mrp = Number(item["MRP"] || 0);
      const locLine = visitorGeo.city ? `${{visitorGeo.city}}, ${{visitorGeo.region || ""}}` : "Website Visitor";
      const pageUrl = `${{location.origin}}${{location.pathname}}?sku=${{encodeURIComponent(sku)}}`;
      const imgRel = item.Image && !String(item.Image).startsWith("data:") ? new URL(item.Image, location.href).href : "";
      syncVisitorGeo("whatsapp_enquiry", sku);
      const msg = [
        `Hello ${{SHOP_NAME}}, I am enquiring from your website about this product:`,
        `Product: ${{item["Item Name"]}}`,
        `Brand: ${{item.Brand || "-"}} | Category: ${{item.Category || "-"}}`,
        `SKU: ${{sku}}`,
        `Website Price: ${{priceStr}}${{mrp > 0 ? " (MRP: Rs. " + mrp + ")" : ""}}`,
        `Highlight Product Link: ${{pageUrl}}`,
        ...(imgRel ? [`Product Photo: ${{imgRel}}`] : []),
        `Visitor Location: ${{locLine}}`,
        `UPI ID (Prepaid): ${{UPI_ID || "-"}}`,
        `Please share availability, installation details & payment confirmation.`
      ].join("\\n");
      openWhatsAppMsg(msg);
    }};

    document.getElementById("heroPayBtn")?.addEventListener("click", () => {{
      renderCartModal();
      document.getElementById("cartModal").classList.add("open");
    }});
    document.getElementById("barWaBtn").addEventListener("click", () => {{
      const msg = buildOrderMessage(false);
      if (msg) {{
        openWhatsAppMsg(msg);
      }} else {{
        renderCartModal();
        document.getElementById("cartModal").classList.add("open");
        document.getElementById("orderHint").textContent = "Select products or use 'Send Payment Details on WhatsApp' above.";
      }}
    }});
    document.getElementById("openCartBtn").addEventListener("click", () => {{
      renderCartModal();
      document.getElementById("cartModal").classList.add("open");
    }});
    document.getElementById("closeCartBtn").addEventListener("click", () => {{
      document.getElementById("cartModal").classList.remove("open");
    }});
    const copyUpiBtn = document.getElementById("copyUpiBtn");
    if (copyUpiBtn && UPI_ID) {{
      copyUpiBtn.addEventListener("click", async () => {{
        await navigator.clipboard.writeText(UPI_ID);
        document.getElementById("orderHint").textContent = "UPI ID copied: " + UPI_ID;
      }});
    }}
    async function submitStorefrontOrderToCloud() {{
      const entries = Object.entries(cart);
      if (!fbDb || !currentAuthUser || !entries.length) return "";
      const trackingCode = "ORD-" + String(Date.now()).slice(-6);
      const dateStr = new Date().toISOString().slice(0, 10);
      const cust = document.getElementById("custName").value.trim() || currentAuthUser.displayName || "Customer";
      const customerPhone = (document.getElementById("custPhone")?.value || "").trim().slice(0, 20);
      const area = document.getElementById("custArea").value.trim() || "Belsand";
      const payRef = document.getElementById("payRef").value.trim().slice(0, 80);
      try {{
        for (const [sku, q] of entries) {{
          const item = ITEMS.find(x => x["Master SKU"] === sku);
          if (!item) continue;
          const sell = Number(item["Selling Price"] || 0);
          await addDoc(collection(fbDb, "orders"), {{
            date: dateStr,
            sku: String(sku).slice(0, 40),
            item: String(item["Item Name"] || sku).slice(0, 150),
            qty: parseInt(q, 10),
            cust: cust.slice(0, 120),
            area: area.slice(0, 120),
            customerUid: currentAuthUser.uid,
            customerEmail: String(currentAuthUser.email || "").toLowerCase(),
            customerPhone,
            trackingCode,
            saleChannel: "Online",
            pay: "Online / UPI",
            payRef,
            amount: Math.max(0, Math.round(sell * parseInt(q, 10))),
            status: "New Order",
            createdBy: currentAuthUser.uid,
            updatedAt: serverTimestamp()
          }});
        }}
        document.getElementById("orderHint").textContent = `Order saved to My Orders! Tracking ID: ${{trackingCode}}`;
        return trackingCode;
      }} catch (err) {{
        return "";
      }}
    }}

    const waPayShareBtn = document.getElementById("waPayShareBtn");
    if (waPayShareBtn) {{
      waPayShareBtn.addEventListener("click", async () => {{
        const tc = await submitStorefrontOrderToCloud();
        let msg = buildOrderMessage(true);
        if (tc) msg += `\\nTracking ID: ${{tc}}`;
        openWhatsAppMsg(msg);
      }});
    }}
    document.getElementById("waOrderBtn").addEventListener("click", async () => {{
      const baseMsg = buildOrderMessage(false);
      if (!baseMsg) {{ document.getElementById("orderHint").textContent = "Please add at least one product first."; return; }}
      const tc = await submitStorefrontOrderToCloud();
      openWhatsAppMsg(tc ? `${{baseMsg}}\\nTracking ID: ${{tc}}` : baseMsg);
    }});
    document.getElementById("copyOrderBtn").addEventListener("click", async () => {{
      const msg = buildOrderMessage();
      if (!msg) {{ document.getElementById("orderHint").textContent = "Please add at least one product first."; return; }}
      await navigator.clipboard.writeText(msg);
      document.getElementById("orderHint").textContent = "Order summary copied!";
    }});

    const acctBtn = document.getElementById("accountMenuBtn");
    const acctMenu = document.getElementById("accountDropdown");
    const closeAcctMenu = () => {{
      if (acctMenu) acctMenu.classList.remove("open");
      if (acctBtn) acctBtn.setAttribute("aria-expanded", "false");
    }};
    acctBtn?.addEventListener("click", (e) => {{
      e.stopPropagation();
      const next = !acctMenu?.classList.contains("open");
      if (acctMenu) acctMenu.classList.toggle("open", next);
      if (acctBtn) acctBtn.setAttribute("aria-expanded", String(!!next));
    }});
    document.addEventListener("click", (e) => {{
      if (acctMenu && acctBtn && !acctMenu.contains(e.target) && !acctBtn.contains(e.target)) closeAcctMenu();
    }});

    document.getElementById("custLoginOpenBtn")?.addEventListener("click", () => {{
      closeAcctMenu();
      document.getElementById("customerModal").classList.add("open");
    }});
    document.getElementById("ddTrackOrdersBtn")?.addEventListener("click", () => {{
      closeAcctMenu();
      document.getElementById("customerModal").classList.add("open");
    }});
    document.getElementById("closeCustModalBtn").addEventListener("click", () => {{
      document.getElementById("customerModal").classList.remove("open");
    }});
    async function triggerCustomerGoogleSignIn() {{
      const errEl = document.getElementById("custErr");
      if (errEl) errEl.textContent = "";
      if (!fbAuth) {{ if (errEl) errEl.textContent = "Firebase loading..."; return; }}
      const provider = new GoogleAuthProvider();
      try {{
        await signInWithPopup(fbAuth, provider);
      }} catch (err) {{
        if (err.code === "auth/popup-blocked") {{
          await signInWithRedirect(fbAuth, provider);
        }} else if (err.code === "auth/unauthorized-domain") {{
          if (errEl) errEl.textContent = "Add '" + location.hostname + "' in Firebase Console -> Authentication -> Settings -> Authorized domains.";
        }} else {{
          if (errEl) errEl.textContent = err.message;
        }}
      }}
    }}
    document.getElementById("custGoogleBtn")?.addEventListener("click", triggerCustomerGoogleSignIn);
    document.getElementById("ddGoogleBtn")?.addEventListener("click", () => {{
      closeAcctMenu();
      triggerCustomerGoogleSignIn();
    }});
    document.getElementById("ddLogoutBtn")?.addEventListener("click", async () => {{
      closeAcctMenu();
      if (fbAuth) await signOut(fbAuth);
    }});
    document.getElementById("custEmailForm").addEventListener("submit", async (e) => {{
      e.preventDefault();
      const errEl = document.getElementById("custErr");
      errEl.textContent = "";
      if (!fbAuth) return;
      try {{
        await signInWithEmailAndPassword(fbAuth, document.getElementById("custEmailIn").value.trim(), document.getElementById("custPassIn").value);
      }} catch (err) {{
        errEl.textContent = err.message;
      }}
    }});
    document.getElementById("custSignUpBtn").addEventListener("click", async () => {{
      const errEl = document.getElementById("custErr");
      errEl.textContent = "";
      if (!fbAuth) return;
      const email = document.getElementById("custEmailIn").value.trim();
      const pass = document.getElementById("custPassIn").value;
      if (!email || pass.length < 6) {{
        errEl.textContent = "Enter a valid email and password (at least 6 characters).";
        return;
      }}
      try {{
        await createUserWithEmailAndPassword(fbAuth, email, pass);
      }} catch (err) {{
        errEl.textContent = err.message;
      }}
    }});
    document.getElementById("custLogoutBtn").addEventListener("click", async () => {{
      if (fbAuth) await signOut(fbAuth);
    }});

    document.getElementById("dealerLoginOpenBtn")?.addEventListener("click", () => {{
      closeAcctMenu();
      document.getElementById("dealerLoginModal").classList.add("open");
    }});
    document.getElementById("closeDealerLoginBtn").addEventListener("click", () => {{
      document.getElementById("dealerLoginModal").classList.remove("open");
    }});
    document.getElementById("dlGoogleBtn").addEventListener("click", async () => {{
      const errEl = document.getElementById("dlErr");
      errEl.textContent = "";
      if (!fbAuth) {{ errEl.textContent = "Firebase loading..."; return; }}
      const provider = new GoogleAuthProvider();
      try {{
        await signInWithPopup(fbAuth, provider);
      }} catch (err) {{
        if (err.code === "auth/popup-blocked") {{
          await signInWithRedirect(fbAuth, provider);
        }} else if (err.code === "auth/unauthorized-domain") {{
          errEl.textContent = "Add '" + location.hostname + "' in Firebase Console -> Authentication -> Settings -> Authorized domains.";
        }} else {{
          errEl.textContent = err.message;
        }}
      }}
    }});
    document.getElementById("dlEmailForm").addEventListener("submit", async (e) => {{
      e.preventDefault();
      const errEl = document.getElementById("dlErr");
      errEl.textContent = "";
      if (!fbAuth) return;
      try {{
        await signInWithEmailAndPassword(fbAuth, document.getElementById("dlEmailIn").value.trim(), document.getElementById("dlPassIn").value);
      }} catch (err) {{
        errEl.textContent = err.message;
      }}
    }});
    document.getElementById("dlLogoutBtn").addEventListener("click", async () => {{
      if (fbAuth) await signOut(fbAuth);
    }});

    searchBox.addEventListener("input", renderGrid);
    catFilter.addEventListener("change", renderGrid);
    brandFilter.addEventListener("change", renderGrid);

    function escHtml(str) {{
      return String(str || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
    }}

    const aiModal = document.getElementById("aiAdvisorModal");
    const aiChatLog = document.getElementById("aiChatLog");
    const aiFollowups = document.getElementById("aiFollowupChips");
    const aiPromptIn = document.getElementById("aiPromptInput");

    function initAiWelcome() {{
      if (!aiChatLog || aiChatLog.children.length) return;
      appendBotMessage(
        "नमस्ते! मैं <b>SS Enterprises Belsand</b> का Smart Tech Advisor हूँ।<br>" +
        "आप ऊपर दिए गए बटन चुनें या नीचे अपनी ज़रूरत लिखें (जैसे: <i>'dukan ke liye 4 camera'</i>, <i>'gaon me wifi'</i>, <i>'okaya battery inverter'</i>, <i>'43 inch tv'</i>) — मैं तुरंत सही प्रोडक्ट्स और पैकेज सुझाऊँगा।",
        [],
        [
          {{ label: "🏪 छोटी दुकान (2-4 Camera)", flow: "cctv_shop" }},
          {{ label: "⚡ घर के लिए Inverter Combo", flow: "power_home" }},
          {{ label: "📡 बिना फाइबर गाँव में Wi-Fi", flow: "wifi_sim" }},
          {{ label: "☀️ Solar System (Okaya/Exide)", flow: "power_solar" }}
        ]
      );
    }}

    function appendUserMessage(text) {{
      const div = document.createElement("div");
      div.className = "ai-msg user";
      div.textContent = text;
      aiChatLog.appendChild(div);
      aiChatLog.scrollTop = aiChatLog.scrollHeight;
    }}

    function appendBotMessage(htmlMsg, itemsList = [], followups = [], waTopic = "") {{
      const div = document.createElement("div");
      div.className = "ai-msg bot";
      let recHtml = "";
      if (itemsList.length) {{
        recHtml = `<div class="ai-rec-list">` + itemsList.map(item => {{
          const sku = item["Master SKU"];
          const gal = getGalleryList(item);
          const thumb = gal[0] ? `<img src="${{gal[0]}}" alt="${{escHtml(item["Item Name"])}}" loading="lazy" />` : "";
          return `<div class="ai-rec-card">
            ${{thumb}}
            <div class="ai-rec-body">
              <div class="ai-rec-title">${{escHtml(item["Item Name"])}}</div>
              <div class="ai-rec-meta">${{escHtml(sku)}} • ${{escHtml(item.Brand)}} • ${{formatPriceHtml(item)}}</div>
              <div class="ai-rec-actions">
                <button type="button" class="btn" style="padding:4px 8px;font-size:0.74rem;" onclick="addToCart('${{sku}}');this.textContent='Added!';">+ Add to Cart</button>
                <button type="button" class="btn btn-outline" style="padding:4px 8px;font-size:0.74rem;" onclick="openGallery('${{sku}}')">Photos</button>
                <button type="button" class="btn" style="padding:4px 8px;font-size:0.74rem;background:#16a34a;" onclick="quickWaOrder('${{sku}}')">WhatsApp</button>
              </div>
            </div>
          </div>`;
        }}).join("") + `</div>`;
        const summarySkus = itemsList.map(x => `${{x["Item Name"]}} (${{x["Master SKU"]}})`).join(", ");
        const advisorMsg = `Hello ${{SHOP_NAME}}, AI Advisor recommended these for my need (${{waTopic || "Product Recommendation"}}): ${{summarySkus}}. Please share final Prepaid rate & availability.`;
        recHtml += `<div style="margin-top:8px;"><button type="button" class="btn" style="width:100%;background:#16a34a;font-size:0.8rem;" onclick="openAdvisorWa('${{encodeURIComponent(advisorMsg)}}')">Send Complete Recommendation on WhatsApp</button></div>`;
      }}
      div.innerHTML = `<div>${{htmlMsg}}</div>${{recHtml}}`;
      aiChatLog.appendChild(div);
      aiChatLog.scrollTop = aiChatLog.scrollHeight;
      aiFollowups.innerHTML = followups.map(f =>
        `<button type="button" class="ai-chip" onclick="handleAiFlow('${{f.flow}}')">${{escHtml(f.label)}}</button>`
      ).join("");
    }}

    window.openAdvisorWa = function(encodedMsg) {{
      openWhatsAppMsg(decodeURIComponent(encodedMsg));
    }};

    function pickBySkus(skus) {{
      const found = [];
      skus.forEach(s => {{
        const it = ITEMS.find(x => x["Master SKU"] === s);
        if (it) found.push(it);
      }});
      return found;
    }}

    window.handleAiFlow = function(flowKey) {{
      if (flowKey === "cctv") {{
        appendUserMessage("CCTV Security Guide");
        appendBotMessage(
          "आपकी जरूरत के हिसाब से <b>CCTV सेटअप</b> चुनें — बताएं कहाँ और कितने कैमरे लगाने हैं?",
          [],
          [
            {{ label: "🏪 दुकान / छोटा ऑफिस (2-4 Camera)", flow: "cctv_shop" }},
            {{ label: "🏠 सिंगल कमरा Wi-Fi कैमरा", flow: "cctv_wifi" }},
            {{ label: "🏢 बड़ा शोरूम / गोदाम (4-8 Camera Kit)", flow: "cctv_big" }},
            {{ label: "🔋 CCTV Backup Battery (12V)", flow: "cctv_batt" }}
          ]
        );
      }} else if (flowKey === "cctv_shop" || flowKey === "cctv_big") {{
        appendUserMessage(flowKey === "cctv_big" ? "4-8 Camera Complete Setup" : "Shop / Home 2-4 Camera Setup");
        const recs = pickBySkus(flowKey === "cctv_big"
          ? ["SS-SEC-008", "SS-SEC-005", "SS-SEC-006", "SS-SEC-007"]
          : ["SS-SEC-001", "SS-SEC-002", "SS-SEC-005", "SS-SEC-008"]);
        appendBotMessage(
          "<b>CP Plus HD &amp; Complete Installation Kit:</b> अंदर के लिए <i>HD Dome</i>, बाहर/गेट के लिए <i>Bullet Camera</i>, 4-Ch DVR व 1TB Surveillance HDD परफेक्ट रहेंगे (Belsand व 20km में लोकल इंस्टॉलेशन उपलब्ध)।",
          recs,
          [{{ label: "🔋 CCTV Backup Battery भी देखें", flow: "cctv_batt" }}, {{ label: "📶 Mobile Live View Wi-Fi", flow: "wifi" }}],
          "CP Plus CCTV Setup"
        );
      }} else if (flowKey === "cctv_wifi") {{
        appendUserMessage("Single Wi-Fi Smart Camera");
        appendBotMessage(
          "बिना भारी वायरिंग के सीधे मोबाइल पर देखने और बात करने (Two-way talk) के लिए <b>Wi-Fi Smart Cameras</b> बेस्ट हैं:",
          pickBySkus(["SS-SEC-004", "SS-SEC-009", "SS-SEC-010", "SS-SEC-003"]),
          [{{ label: "📶 SIM Wi-Fi Router देखें", flow: "wifi_sim" }}],
          "Single Wi-Fi Smart Camera"
        );
      }} else if (flowKey === "cctv_batt") {{
        appendUserMessage("CCTV Backup Battery");
        appendBotMessage(
          "बिजली जाने पर भी कैमरा/राउटर चालू रखने के लिए <b>Lucas 12V 7.2Ah Battery</b> और <b>CCTV Power Kit</b> चुनें:",
          pickBySkus(["SS-SEC-011", "SS-SEC-007"]),
          [],
          "CCTV Backup Battery"
        );
      }} else if (flowKey === "power") {{
        appendUserMessage("Inverter & Battery Advisor");
        appendBotMessage(
          "आपके घर या दुकान का लोड कितना है? नीचे से चुनें:",
          [],
          [
            {{ label: "🏠 घर: 3-4 पंखे, लाइट, TV (Inverter+Battery)", flow: "power_home" }},
            {{ label: "🔋 ब्रांड वाइज Tubular Battery (Okaya/Exide/Luminous)", flow: "power_brands" }},
            {{ label: "☀️ Solar Panel + Solar Battery (Zero Bill)", flow: "power_solar" }}
          ]
        );
      }} else if (flowKey === "power_home") {{
        appendUserMessage("Home Inverter + Battery Combo");
        appendBotMessage(
          "घर/दुकान में 4–8 घंटे लंबे बैकअप के लिए <b>Pure Sine Wave Inverter + Tubular Battery Combo</b> सबसे सुरक्षित और किफ़ायती विकल्प है:",
          pickBySkus(["SS-APP-003", "SS-APP-018", "SS-APP-008", "SS-APP-013"]),
          [{{ label: "🔋 Okaya / Exide / Luminous Batteries", flow: "power_brands" }}],
          "Home Inverter Battery Combo"
        );
      }} else if (flowKey === "power_brands") {{
        appendUserMessage("Compare Okaya, Exide & Luminous Batteries");
        appendBotMessage(
          "Belsand स्टोर पर तीनों टॉप ब्रांड्स की जेन्युइन <b>Tubular Batteries</b> कंपनी वारंटी के साथ उपलब्ध हैं:",
          pickBySkus(["SS-APP-009", "SS-APP-010", "SS-APP-012", "SS-APP-002"]),
          [{{ label: "☀️ Solar Backup देखें", flow: "power_solar" }}],
          "Tubular Inverter Battery"
        );
      }} else if (flowKey === "power_solar") {{
        appendUserMessage("Solar Panel & Battery System");
        appendBotMessage(
          "बिजली बिल बचाने और दिन-रात बैकअप के लिए <b>Okaya 550Wp Solar Panel / MPPT PCU</b> और <b>Exide Solar Tubular (60M Warranty)</b> बेस्ट कॉम्बो है:",
          pickBySkus(["SS-APP-023", "SS-APP-022"]),
          [],
          "Solar Panel & Battery System"
        );
      }} else if (flowKey === "wifi") {{
        appendUserMessage("Wi-Fi & Internet Setup");
        appendBotMessage(
          "बताएं आपके यहाँ फाइबर/ब्रॉडबैंड कनेक्शन है या सिर्फ मोबाइल SIM से Wi-Fi चलाना है?",
          [],
          [
            {{ label: "📡 बिना फाइबर: 4G/5G SIM Wi-Fi Router", flow: "wifi_sim" }},
            {{ label: "🚀 Broadband / Dual-Band + Extender", flow: "wifi_home" }},
            {{ label: "🏢 बड़ा घर (2-3 फ्लोर Mesh Wi-Fi)", flow: "wifi_mesh" }}
          ]
        );
      }} else if (flowKey === "wifi_sim") {{
        appendUserMessage("Village / Shop SIM Wi-Fi Router");
        appendBotMessage(
          "अगर फाइबर लाइन नहीं है, तो <b>4G/5G SIM Router</b> (सीधे Jio/Airtel SIM लगाएं और CCTV/TV/Phone चलाएं) सबसे सही है:",
          pickBySkus(["SS-NET-003", "SS-NET-001", "SS-NET-004"]),
          [],
          "4G/5G SIM Wi-Fi Router"
        );
      }} else if (flowKey === "wifi_home" || flowKey === "wifi_mesh") {{
        appendUserMessage("Home / Multi-Floor Wi-Fi");
        appendBotMessage(
          "बढ़िया स्पीड और पूरे घर में सिग्नल के लिए ये नेटवर्किंग डिवाइसेस चुनें:",
          pickBySkus(flowKey === "wifi_mesh" ? ["SS-NET-002", "SS-NET-004", "SS-NET-005"] : ["SS-NET-001", "SS-NET-004", "SS-NET-006"]),
          [],
          "Home Wi-Fi & Networking"
        );
      }} else if (flowKey === "smart") {{
        appendUserMessage("Smart Home & Biometric Lock");
        appendBotMessage(
          "घर या ऑफिस को मोबाइल से कंट्रोल और सुरक्षित करने के लिए <b>Video Doorbell</b>, <b>Biometric Lock</b> व <b>Smart Plug/Switch</b> बेस्ट हैं:",
          pickBySkus(["SS-SMT-004", "SS-SMT-005", "SS-SMT-001", "SS-SMT-002"]),
          [],
          "Smart Home & Security"
        );
      }} else if (flowKey === "appliances") {{
        appendUserMessage("TV, Cooler, Furniture & Appliances");
        appendBotMessage(
          "दुकान में कौन-सी कैटेगरी देखना चाहते हैं?",
          [],
          [
            {{ label: "📺 Smart LED TV & Dish TV", flow: "app_tv" }},
            {{ label: "❄️ Cooler, Fan, Fridge & Washing Machine", flow: "app_cool" }},
            {{ label: "🛋️ Sofa Set & Steel/Wooden Almirah", flow: "app_fur" }},
            {{ label: "🍳 Geyser, Induction & Gas Stove", flow: "app_kit" }}
          ]
        );
      }} else if (flowKey === "app_tv") {{
        appendUserMessage("Smart LED TV & Dish TV");
        appendBotMessage("नया <b>Samsung Crystal UHD / Xiaomi Google TV</b> और <b>Dish TV DTH सेटअप</b>:", pickBySkus(["SS-APP-019", "SS-APP-014", "SS-APP-015"]), [], "LED TV & Dish TV");
      }} else if (flowKey === "app_cool") {{
        appendUserMessage("Cooler, Fan, Fridge & Washer");
        appendBotMessage("गर्मी और होम अप्लायंसेज की बेस्ट रेंज (असली फोटो के साथ):", pickBySkus(["SS-APP-016", "SS-APP-017", "SS-APP-004", "SS-APP-006"]), [], "Home Cooling & Appliances");
      }} else if (flowKey === "app_fur") {{
        appendUserMessage("Sofa & Almirah Furniture");
        appendBotMessage("मजबूत <b>Steel Almirah</b>, <b>Wooden Showcase</b> और प्रीमियम <b>Sofa Sets</b>:", pickBySkus(["SS-FUR-001", "SS-FUR-004", "SS-FUR-002", "SS-FUR-003"]), [], "Sofa & Almirah Furniture");
      }} else if (flowKey === "app_kit") {{
        appendUserMessage("Geyser, Induction & Gas Stove");
        appendBotMessage("किचन और बाथरूम के लिए सुरक्षित इलेक्ट्रिक व गैस अप्लायंसेज:", pickBySkus(["SS-APP-024", "SS-APP-025", "SS-APP-028", "SS-ELE-001"]), [], "Kitchen Appliances & Geyser");
      }} else if (flowKey === "budget5k") {{
        appendUserMessage("Products Under Rs. 5,000");
        const under5k = ITEMS.filter(x => Number(x["Selling Price"] || 0) > 0 && Number(x["Selling Price"]) <= 5000)
          .sort((a, b) => Number(a["Selling Price"]) - Number(b["Selling Price"]))
          .slice(0, 4);
        appendBotMessage("₹5,000 के अंदर हमारे सबसे लोकप्रिय प्राइस्ड आइटम्स:", under5k, [{{ label: "📷 CCTV Kit भी देखें", flow: "cctv_shop" }}], "Budget Under Rs. 5000");
      }}
    }};

    function runAiFreeQuery(rawText) {{
      const q = rawText.toLowerCase();
      const synonyms = {{
        cctv: ["cctv", "camera", "camra", "dvr", "nvr", "dome", "bullet", "surveillance", "suraksha", "night", "cp plus", "sparsh", "imou", "dukan", "shop", "कैमरा"],
        power: ["inverter", "invater", "battery", "betry", "backup", "bijli", "light", "solar", "okaya", "exide", "luminous", "microtek", "amaze", "tubular", "इन्वर्टर", "बैटरी", "सोलर"],
        wifi: ["wifi", "wi-fi", "router", "sim", "internet", "net", "network", "mesh wi", "mesh router", "extender", "gaon", "village", "fiber", "वाईफाई", "राउटर"],
        smart: ["smart", "lock", "doorbell", "biometric", "fingerprint", "plug", "switch", "bulb", "alexa", "voice"],
        tv: ["tv", "led", "samsung", "xiaomi", "mi", "dish", "dth", "setup box", "hd", "43", "32", "टीवी"],
        furniture: ["sofa", "almirah", "almari", "cupboard", "wardrobe", "locker", "furniture", "showcase", "सोफा", "अलमारी"],
        appliances: ["fridge", "refrigerator", "washer", "washing", "cooler", "fan", "pankha", "geyser", "heater", "induction", "gas", "stove", "chulha", "speaker", "dj", "zebronics", "torch", "mosquito", "racket", "extension", "कूलर", "फ्रिज", "पंखा"]
      }};
      const stopWords = new Set(["me", "ke", "ka", "ki", "ko", "se", "pe", "par", "hai", "hain", "ho", "aur", "ya", "to", "toh", "the", "for", "and", "with", "need", "want", "liye", "chahiye", "lena", "wale", "wala", "ek", "do", "kam"]);
      const allowTwo = new Set(["tv", "ac", "4g", "5g", "mi", "dj", "hd"]);
      const tokens = q.split(/[\\s,?.!]+/).filter(t => t && !stopWords.has(t) && (t.length >= 3 || allowTwo.has(t)));
      const underMatch = q.match(/(?:under|below|kam|upto)\\s*(?:rs\\.?|₹)?\\s*(\\d{{3,5}})/i);
      const maxBudget = underMatch ? Number(underMatch[1]) : 0;

      const scored = ITEMS.map(item => {{
        const hay = `${{item["Item Name"]}} ${{item.Brand}} ${{item.Category}} ${{item["Customer Description"]}} ${{item["Master SKU"]}}`.toLowerCase();
        let score = 0;
        tokens.forEach(t => {{
          if (hay.includes(t)) score += 6;
        }});
        Object.values(synonyms).forEach(group => {{
          const userHit = group.some(w => q.includes(w));
          const itemHit = group.some(w => hay.includes(w));
          if (userHit && itemHit) score += 5;
        }});
        const price = Number(item["Selling Price"] || 0);
        if (maxBudget > 0) {{
          if (price > 0 && price <= maxBudget) score += 8;
          else if (price > maxBudget) score -= 10;
        }}
        return {{ item, score }};
      }}).filter(x => x.score > 0).sort((a, b) => b.score - a.score);

      const top = scored.slice(0, 4).map(x => x.item);
      if (top.length) {{
        appendBotMessage(
          `आपकी जरूरत <b>"${{escHtml(rawText)}}"</b> के अनुसार सबसे सही <b>${{top.length}} प्रोडक्ट्स</b> नीचे दिए हैं:` +
          (maxBudget > 0 ? ` (बजट सीमा: ₹${{maxBudget}})` : ""),
          top,
          [
            {{ label: "📷 CCTV Guide", flow: "cctv" }},
            {{ label: "🔋 Inverter Guide", flow: "power" }},
            {{ label: "📶 SIM Wi-Fi", flow: "wifi_sim" }}
          ],
          rawText
        );
      }} else {{
        appendBotMessage(
          `<b>"${{escHtml(rawText)}}"</b> के लिए सटीक मैच नहीं मिला — नीचे कैटेगरी चुनें या WhatsApp (+${{WA_NUMBER}}) पर पूछें:`,
          [],
          [
            {{ label: "📷 CCTV Kits", flow: "cctv" }},
            {{ label: "🔋 Inverter & Solar", flow: "power" }},
            {{ label: "🛋️ Sofa & Almirah", flow: "app_fur" }},
            {{ label: "❄️ Cooler, TV & Kitchen", flow: "appliances" }}
          ],
          rawText
        );
      }}
    }}

    function openAiModal() {{
      initAiWelcome();
      aiModal.classList.add("open");
      setTimeout(() => aiPromptIn?.focus(), 120);
    }}
    window.openAiPreset = function(flowKey) {{
      openAiModal();
      handleAiFlow(flowKey);
    }};
    document.getElementById("aiFabBtn")?.addEventListener("click", openAiModal);
    document.getElementById("heroAiOpenBtn")?.addEventListener("click", openAiModal);
    document.getElementById("bannerAiOpenBtn")?.addEventListener("click", openAiModal);
    document.getElementById("closeAiModalBtn")?.addEventListener("click", () => aiModal.classList.remove("open"));
    document.getElementById("cmpTrayBtn")?.addEventListener("click", () => {{
      renderCompareModal();
      document.getElementById("compareModal").classList.add("open");
    }});
    document.getElementById("closeCompareBtn")?.addEventListener("click", () => {{
      document.getElementById("compareModal").classList.remove("open");
    }});
    document.getElementById("clearCompareBtn")?.addEventListener("click", () => {{
      compareSet.clear();
      document.getElementById("cmpCount").textContent = "0";
      document.getElementById("cmpTrayBtn").classList.remove("show");
      document.getElementById("compareModal").classList.remove("open");
      renderGrid();
    }});
    document.getElementById("pinCheckBtn")?.addEventListener("click", () => {{
      const pin = (document.getElementById("pinInput")?.value || "").replace(/\\D/g, "").slice(0, 6);
      const res = document.getElementById("pinResult");
      if (!res) return;
      const covered = new Set(COVERED_PINS);
      if (covered.has(pin)) {{
        res.style.color = "#166534";
        res.textContent = `48h Local Delivery Available (${{pin}})`;
      }} else if (pin.length === 6) {{
        res.style.color = "#b45309";
        res.textContent = `20km limit around 843316 — confirm PIN ${{pin}} on WhatsApp`;
      }} else {{
        res.style.color = "#dc2626";
        res.textContent = "Enter 6-digit PIN code";
      }}
    }});
    document.getElementById("aiPromptForm")?.addEventListener("submit", (e) => {{
      e.preventDefault();
      const val = aiPromptIn.value.trim();
      if (!val) return;
      aiPromptIn.value = "";
      initAiWelcome();
      appendUserMessage(val);
      runAiFreeQuery(val);
    }});
    function formatReviewCount(count) {{
      const n = Number(count || 0);
      if (n >= 1000) {{
        const k = (n / 1000).toFixed(1).replace(/\\.0$/, "");
        return `${{k}}k`;
      }}
      return String(n);
    }}

    function renderStarsText(val) {{
      const clamped = Math.max(0, Math.min(5, Number(val || 0)));
      const pct = Math.round((clamped / 5) * 1000) / 10;
      return `<span class="rev-stars-meter" aria-label="${{clamped.toFixed(1)}} out of 5 stars"><span class="rev-stars-base">★★★★★</span><span class="rev-stars-fill" style="width:${{pct}}%;">★★★★★</span></span>`;
    }}

    function getProductRatingSummary(sku) {{
      const list = PRODUCT_REVIEWS.filter(r => r && r.sku === sku && r.hidden !== true);
      if (!list.length) return {{ count: 0, avg: 0, list: [] }};
      const sum = list.reduce((s, r) => s + (Number(r.rating) || 0), 0);
      return {{ count: list.length, avg: sum / list.length, list }};
    }}

    function renderGalleryReviews(sku) {{
      const box = document.getElementById("galReviewsBox");
      if (!box) return;
      const rs = getProductRatingSummary(sku);
      const headerHtml = `<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px;margin-bottom:8px;">
        <strong style="font-size:0.9rem;">Customer Reviews (${{rs.count}})${{rs.count ? ` • <span class="rev-stars">${{renderStarsText(rs.avg)}}</span> ${{rs.avg.toFixed(1)}}/5` : ""}}</strong>
        <button type="button" class="btn btn-outline" style="padding:4px 9px;font-size:0.75rem;" onclick="openProductReviews('${{escHtml(sku)}}')">+ Write Verified Review</button>
      </div>`;
      if (!rs.count) {{
        box.innerHTML = headerHtml + `<p style="margin:0;font-size:0.8rem;color:var(--muted);">No reviews yet. Delivered buyers &amp; Belsand shop visitors can be the first to rate!</p>`;
        return;
      }}
      box.innerHTML = headerHtml + rs.list.slice(0, 6).map(r => {{
        const badge = r.verificationType === "online_delivery"
          ? `<span class="rev-badge delivery">✓ Verified Online Delivery</span>`
          : `<span class="rev-badge shop">🏪 Verified Belsand Shop Visit</span>`;
        return `<div class="rev-card" style="margin-bottom:8px;">
          <div style="display:flex;justify-content:space-between;gap:8px;align-items:center;flex-wrap:wrap;">
            <span class="rev-stars">${{renderStarsText(r.rating)}}</span>
            ${{badge}}
          </div>
          ${{r.comment ? `<p style="margin:0;font-size:0.82rem;">${{escHtml(r.comment)}}</p>` : ""}}
          <div style="font-size:0.73rem;color:var(--muted);">By <strong>${{escHtml(r.reviewerName || "Customer")}}</strong>${{r.area ? " • " + escHtml(r.area) : ""}}</div>
        </div>`;
      }}).join("");
    }}

    function populateReviewFilters() {{
      const prodFilter = document.getElementById("revProdFilter");
      const modalSel = document.getElementById("revSkuSelect");
      const opts = ITEMS.map(it => `<option value="${{escHtml(it["Master SKU"])}}">${{escHtml(it["Item Name"])}} (${{escHtml(it["Master SKU"])}})</option>`).join("");
      if (prodFilter) {{
        const prev = prodFilter.value;
        prodFilter.innerHTML = `<option value="">All Products</option>` + opts;
        prodFilter.value = prev;
      }}
      if (modalSel) {{
        const prev = modalSel.value || revActiveSku;
        modalSel.innerHTML = opts;
        if (prev && ITEMS.some(x => x["Master SKU"] === prev)) modalSel.value = prev;
      }}
    }}

    function renderReviewsWall() {{
      const wall = document.getElementById("reviewsWallGrid");
      const sub = document.getElementById("revSummarySub");
      if (!wall) return;
      const srcVal = document.getElementById("revSourceFilter")?.value || "";
      const prodVal = document.getElementById("revProdFilter")?.value || "";
      const visible = PRODUCT_REVIEWS.filter(r => r && r.hidden !== true);
      if (sub) {{
        if (visible.length) {{
          const avg = visible.reduce((s, r) => s + (Number(r.rating) || 0), 0) / visible.length;
          sub.textContent = `★ ${{avg.toFixed(1)}} / 5 average across ${{visible.length}} verified review(s) — only delivered orders & Belsand showroom visitors.`;
        }} else {{
          sub.textContent = "Only verified delivered online orders or Belsand showroom visitors can submit a rating.";
        }}
      }}
      const list = visible.filter(r => (!srcVal || r.verificationType === srcVal) && (!prodVal || r.sku === prodVal));
      if (!list.length) {{
        wall.innerHTML = `<div style="grid-column:1/-1;background:#f8fafc;border:1px dashed var(--border);border-radius:12px;padding:14px;font-size:0.84rem;color:var(--muted);">No reviews match this filter yet. Customers whose online order is marked <strong>Delivered / Sold</strong> or who visited the <strong>Belsand Shop</strong> can add the first rating!</div>`;
        return;
      }}
      wall.innerHTML = list.slice(0, 12).map(r => {{
        const badge = r.verificationType === "online_delivery"
          ? `<span class="rev-badge delivery">✓ Online Delivery</span>`
          : `<span class="rev-badge shop">🏪 Belsand Shop Visit</span>`;
        const dt = r.createdAt && r.createdAt.seconds ? new Date(r.createdAt.seconds * 1000).toISOString().slice(0, 10) : "";
        return `<article class="rev-card">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;">
            <span class="rev-stars" style="font-size:0.95rem;">${{renderStarsText(r.rating)}}</span>
            ${{badge}}
          </div>
          <a href="?sku=${{encodeURIComponent(r.sku)}}" onclick="event.preventDefault(); openGallery('${{escHtml(r.sku)}}')" style="font-weight:700;font-size:0.85rem;color:#0369a1;text-decoration:none;">${{escHtml(r.itemName || r.sku)}}</a>
          ${{r.comment ? `<p style="margin:0;font-size:0.82rem;color:var(--text);line-height:1.4;">${{escHtml(r.comment)}}</p>` : `<p style="margin:0;font-size:0.78rem;color:var(--muted);font-style:italic;">Rated ${{r.rating}}/5 stars</p>`}}
          <div style="font-size:0.74rem;color:var(--muted);margin-top:auto;"><strong>${{escHtml(r.reviewerName || "Customer")}}</strong>${{r.area ? " • " + escHtml(r.area) : ""}}${{dt ? " • " + dt : ""}}</div>
        </article>`;
      }}).join("");
    }}

    window.setReviewMode = function(modeVal) {{
      revSelectedMode = modeVal === "shop_visit" ? "shop_visit" : "online_delivery";
      document.getElementById("revModeOnlineBtn")?.classList.toggle("active", revSelectedMode === "online_delivery");
      document.getElementById("revModeShopBtn")?.classList.toggle("active", revSelectedMode === "shop_visit");
      const shopRow = document.getElementById("revShopCodeRow");
      if (shopRow) shopRow.style.display = revSelectedMode === "shop_visit" ? "" : "none";
      refreshReviewEligibility();
    }};

    function refreshReviewEligibility() {{
      const sku = document.getElementById("revSkuSelect")?.value || revActiveSku;
      revActiveSku = sku;
      const authBox = document.getElementById("revAuthBox");
      const eligBox = document.getElementById("revEligibilityBox");
      const submitBtn = document.getElementById("revSubmitBtn");
      if (authBox) {{
        if (currentAuthUser) {{
          authBox.innerHTML = `Signed in as <strong>${{escHtml(currentAuthUser.displayName || currentAuthUser.email || "Verified User")}}</strong>`;
          const nmIn = document.getElementById("revNameIn");
          if (nmIn && !nmIn.value.trim() && currentAuthUser.displayName) nmIn.value = currentAuthUser.displayName;
        }} else {{
          authBox.innerHTML = `<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
            <span>Please sign in with Google once to verify your rating:</span>
            <button type="button" class="btn" style="padding:5px 10px;font-size:0.76rem;background:#0284c7;" onclick="document.getElementById('custGoogleBtn')?.click()">Sign in with Google</button>
          </div>`;
        }}
      }}
      const allOrders = [...custOrdersUid, ...custOrdersEmail];
      const deliveredOrder = allOrders.find(o => o && o.sku === sku && o.status === "Delivered / Sold");
      const pendingOrder = !deliveredOrder ? allOrders.find(o => o && o.sku === sku) : null;
      revMatchedOrderId = deliveredOrder ? deliveredOrder.id : "";
      if (eligBox) {{
        if (revSelectedMode === "online_delivery") {{
          if (!currentAuthUser) {{
            eligBox.style.background = "#fefce8";
            eligBox.style.border = "1px solid #fde047";
            eligBox.style.color = "#854d0e";
            eligBox.innerHTML = "Google se sign in karne par aapke <strong>Delivered</strong> online orders automatic verify ho jaayenge.";
          }} else if (deliveredOrder) {{
            eligBox.style.background = "#f0fdf4";
            eligBox.style.border = "1px solid #86efac";
            eligBox.style.color = "#166534";
            eligBox.innerHTML = `✓ <strong>Delivered Online Order Verified!</strong> (Track: ${{escHtml(deliveredOrder.trackingCode || deliveredOrder.id)}}) — You can submit your rating below.`;
          }} else if (pendingOrder) {{
            eligBox.style.background = "#fefce8";
            eligBox.style.border = "1px solid #fde047";
            eligBox.style.color = "#854d0e";
            eligBox.innerHTML = `⏳ Aapka online order abhi <strong>${{escHtml(pendingOrder.status || "Pending")}}</strong> par hai. Delivery (<strong>Delivered / Sold</strong>) complete hone ke baad rating khulegi.`;
          }} else {{
            eligBox.style.background = "#f8fafc";
            eligBox.style.border = "1px solid var(--border)";
            eligBox.style.color = "var(--muted)";
            eligBox.innerHTML = `Is Google account par is product ka delivered online order nahi mila. Agar aapne <strong>Belsand showroom par aakar product dekha ya kharida hai</strong>, to upar <strong>&quot;Visited Belsand Shop&quot;</strong> chunein.`;
          }}
        }} else {{
          eligBox.style.background = "#eff6ff";
          eligBox.style.border = "1px solid #bfdbfe";
          eligBox.style.color = "#1e40af";
          eligBox.innerHTML = `🏪 <strong>Belsand Showroom Visitor Verification:</strong> Dukaan par product dekhne ya offline kharidne wale grahak counter par mila Showroom Visit Code daalkar turant rating de sakte hain.`;
        }}
      }}
      if (submitBtn) {{
        const okOnline = revSelectedMode === "online_delivery" && Boolean(currentAuthUser && revMatchedOrderId);
        const okShop = revSelectedMode === "shop_visit" && Boolean(currentAuthUser);
        submitBtn.disabled = !(okOnline || okShop);
        submitBtn.style.opacity = submitBtn.disabled ? "0.6" : "1";
      }}
    }}

    window.openProductReviews = function(sku = "") {{
      populateReviewFilters();
      const sel = document.getElementById("revSkuSelect");
      if (sku && sel && ITEMS.some(x => x["Master SKU"] === sku)) sel.value = sku;
      revActiveSku = sel?.value || sku || (ITEMS[0] ? ITEMS[0]["Master SKU"] : "");
      const sp = new URLSearchParams(location.search).get("shop_visit");
      if (sp) {{
        const vcIn = document.getElementById("revVisitCodeIn");
        if (vcIn && !vcIn.value) vcIn.value = sp;
        setReviewMode("shop_visit");
      }} else {{
        setReviewMode(revSelectedMode);
      }}
      document.getElementById("revSubmitMsg").textContent = "";
      document.getElementById("reviewModal").classList.add("open");
    }};

    document.getElementById("closeReviewModalBtn")?.addEventListener("click", () => {{
      document.getElementById("reviewModal").classList.remove("open");
    }});
    document.getElementById("revSkuSelect")?.addEventListener("change", refreshReviewEligibility);
    document.getElementById("revSourceFilter")?.addEventListener("change", renderReviewsWall);
    document.getElementById("revProdFilter")?.addEventListener("change", renderReviewsWall);
    document.querySelectorAll("#revStarPicker .star-btn").forEach(btn => {{
      btn.addEventListener("click", () => {{
        revSelectedStar = Number(btn.getAttribute("data-star") || 5);
        document.querySelectorAll("#revStarPicker .star-btn").forEach(b => {{
          b.classList.toggle("active", Number(b.getAttribute("data-star")) <= revSelectedStar);
        }});
      }});
    }});
    document.getElementById("revSubmitBtn")?.addEventListener("click", () => {{
      if (window.submitVerifiedProductReview) window.submitVerifiedProductReview();
    }});

    populateReviewFilters();
    renderReviewsWall();
    renderGrid();
    updateCartBar();
    const initShopVisit = new URLSearchParams(location.search).get("shop_visit");
    if (initShopVisit) {{
      const skuParam = new URLSearchParams(location.search).get("review_sku") || urlSku || "";
      setTimeout(() => openProductReviews(skuParam), 200);
    }}
    if (new URLSearchParams(location.search).get("login") === "1") {{
      document.getElementById("dealerLoginModal").classList.add("open");
    }}
    if (urlSku) {{
      const cardEl = document.getElementById("card-" + urlSku);
      if (cardEl) {{
        setTimeout(() => {{
          cardEl.scrollIntoView({{ behavior: "smooth", block: "center" }});
          openGallery(urlSku);
        }}, 250);
      }}
    }}
  </script>
</body>
</html>
"""


def main() -> int:
    rows = load_rows(CATALOG_CSV)
    profile = load_profile(CONFIG_JSON)
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build_storefront_html(rows, profile), encoding="utf-8")
    print(f"Storefront generated: {OUT_HTML} ({len(rows)} products)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
