"""Multi-Role PWA Management App Builder for SS Enterprises Belsand.

Reads 01_inventory/catalog_details.csv and config/business_profile.json and
generates 08_management_app/index.html supporting:
1. Firebase Cloud Sync Mode (Google Sign-In / Email-Password + Cloud Firestore
   real-time sync across Owner, Manager, and Staff devices on Spark free tier)
2. Offline / Demo 6-Digit PIN Mode (localStorage fallback)
"""

import csv
import html
import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
CATALOG_CSV = BASE_DIR / "01_inventory" / "catalog_details.csv"
CONFIG_JSON = BASE_DIR / "config" / "business_profile.json"
OUT_HTML = BASE_DIR / "08_management_app" / "index.html"


def load_rows(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def load_profile(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def build_app_html(rows: list[dict], profile: dict) -> str:
    loc = profile.get("location", {})
    contact = profile.get("contact", {})
    tax = profile.get("tax_and_payments", {})
    listings = profile.get("online_listings", {})

    shop_name = html.escape(profile.get("business_name", "SS Enterprises Belsand"))
    shop_name_raw = profile.get("business_name", "SS Enterprises Belsand")
    buffer_max = int(profile.get("inventory_rules", {}).get("reorder_buffer_max", 2))
    gstin_raw = (tax.get("gstin") or "").strip()
    gstin_label = f" • GSTIN: {html.escape(gstin_raw)}" if gstin_raw and "[FILL" not in gstin_raw else ""
    wa_raw = (contact.get("whatsapp_number") or "").strip()
    wa_label = f" • {html.escape(wa_raw)}" if wa_raw and "[FILL" not in wa_raw else ""
    address_raw = (loc.get("full_address") or "Belsand, Sitamarhi-843316, Bihar").strip()
    address_esc = html.escape(address_raw)
    upi_raw = (tax.get("upi_id") or "").strip()
    upi_esc = html.escape(upi_raw) if upi_raw and "[FILL" not in upi_raw else ""
    gstin_esc = html.escape(gstin_raw) if gstin_raw and "[FILL" not in gstin_raw else ""
    wa_esc = html.escape(wa_raw) if wa_raw and "[FILL" not in wa_raw else ""
    hours_raw = (contact.get("business_hours") or "8:00 AM - 8:00 PM (Daily)").strip()
    email_raw = (contact.get("email") or "dineshpayphone203@gmail.com").strip()
    areas_raw = ", ".join(loc.get("target_areas", ["Belsand", "Sitamarhi", "Parsauni", "Riga", "Runnisaidpur", "Bajpatti"]))
    gbp_raw = (listings.get("google_business_profile") or "").strip()
    maps_raw = (loc.get("google_maps_url") or "").strip()
    google_shop_raw = gbp_raw if (gbp_raw and "[FILL" not in gbp_raw) else maps_raw
    jd_raw = (listings.get("justdial_shortlink") or listings.get("justdial") or "").strip()
    fb_raw = (listings.get("facebook_page") or "").strip()
    ig_raw = (listings.get("instagram_page") or "").strip()

    default_cfg = {
        "business_name": shop_name_raw,
        "address": address_raw,
        "landmark": "Near Belsand Middle School",
        "hours": hours_raw,
        "whatsapp": wa_raw,
        "phone": wa_raw,
        "email": email_raw,
        "gstin": gstin_raw if "[FILL" not in gstin_raw else "",
        "upiId": upi_raw if "[FILL" not in upi_raw else "",
        "upiQrUrl": (tax.get("upi_qr_image") or "images/upi_qr.png").strip(),
        "topBarText": f"Delivering within 20 km of Belsand (PIN {loc.get('pin_code', '843316')}) within 48 hours • Open Daily: {hours_raw}",
        "heroSubtext": areas_raw,
        "promoText": "सही CCTV सेट, इन्वर्टर-बैटरी बैकअप, गाँव के लिए SIM Wi-Fi या होम अप्लायंस सेकंडों में चुनें (Hindi / Hinglish / English)",
        "coveredPins": "843301, 843316, 843325, 843327, 843328, 843329",
        "googleShopUrl": google_shop_raw,
        "googleMapsUrl": maps_raw,
        "justdialUrl": jd_raw,
        "facebookUrl": "" if "[FILL" in fb_raw else fb_raw,
        "instagramUrl": "" if "[FILL" in ig_raw else ig_raw,
        "copyrightText": f"© 2026 {shop_name_raw}. All Rights Reserved.",
        "banners": {
            "banner1": "images/banner_ss_enterprises.jpg",
            "banner2": "images/banner_dinesh_shop.jpg",
        },
        "trustCards": {
            "card1Title": "Official Brand Warranty",
            "card1Sub": "Genuine CP Plus, Okaya, Exide, Luminous & Samsung",
            "card2Title": "Official GST Invoice",
            "card2Sub": f"Verified Tax Billing ({gstin_raw or '10CRYPK8054K1Z8'})",
            "card3Title": "48h Local Delivery & Setup",
            "card3Sub": "Belsand PIN 843316 + 20 km service zone",
            "card4Title": "Secure Prepaid UPI",
            "card4Sub": f"Direct UPI ({upi_raw or '9931084367@ybl'}) + Live Tracking",
        },
        "sectionVisibility": {
            "topBar": True,
            "banners": True,
            "aiAdvisor": True,
            "trustStrip": True,
            "showroomDesk": True,
            "shopPhotos": True,
            "storeInfo": True,
            "siteFooter": True,
        },
    }

    pins = profile.get("ops_role_pins", {})
    default_pins = {
        "owner": str(pins.get("owner", "112233")),
        "manager": str(pins.get("manager", "223344")),
        "staff": str(pins.get("staff", "334455")),
    }
    items_json = json.dumps(rows, ensure_ascii=False)
    pins_json = json.dumps(default_pins)
    default_cfg_json = json.dumps(default_cfg, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="theme-color" content="#0284c7" />
  <link rel="icon" type="image/x-icon" href="./favicon.ico" />
  <link rel="icon" type="image/png" sizes="192x192" href="./icon-192.png" />
  <link rel="apple-touch-icon" href="./icon-192.png" />
  <link rel="manifest" href="./manifest.webmanifest" />
  <title>{shop_name} — Ops Management App</title>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js" crossorigin="anonymous" referrerpolicy="no-referrer"></script>
  <script src="https://cdn.sheetjs.com/xlsx-0.20.3/package/dist/xlsx.full.min.js" crossorigin="anonymous" referrerpolicy="no-referrer"></script>
  <style>
    :root {{
      --bg: #0f172a; --card: #1e293b; --content: #0b1220; --border: #334155;
      --text: #f1f5f9; --muted: #94a3b8; --primary: #38bdf8; --green: #22c55e; --amber: #f59e0b; --red: #ef4444;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: system-ui, -apple-system, Segoe UI, sans-serif; background: var(--bg); color: var(--text); padding: 14px 12px 64px; }}
    .wrap {{ max-width: 1120px; margin: 0 auto; display: flex; flex-direction: column; gap: 14px; }}
    .login-card {{ max-width: 430px; margin: 28px auto; background: var(--card); border: 1px solid var(--border); border-radius: 16px; padding: 22px; }}
    .login-card h1 {{ margin: 0 0 6px; font-size: 1.25rem; text-align: center; }}
    .divider {{ display: flex; align-items: center; gap: 10px; color: var(--muted); font-size: 0.78rem; margin: 14px 0; }}
    .divider::before, .divider::after {{ content: ""; flex: 1; height: 1px; background: var(--border); }}
    .pin-input {{ width: 100%; text-align: center; font-size: 1.3rem; letter-spacing: 6px; padding: 10px; margin: 8px 0; border-radius: 10px; border: 1px solid var(--border); background: var(--content); color: var(--text); }}
    header {{ background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 14px 16px; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; }}
    h1 {{ margin: 0; font-size: 1.15rem; }}
    .sub {{ margin: 2px 0 0; font-size: 0.8rem; color: var(--muted); }}
    .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(165px, 1fr)); gap: 10px; }}
    .kpi {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 12px 14px; }}
    .kpi-label {{ font-size: 0.76rem; color: var(--muted); }}
    .kpi-val {{ font-size: 1.25rem; font-weight: 700; margin-top: 4px; }}
    .panel {{ background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 14px 16px; }}
    .panel-head {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 10px; }}
    .panel h2 {{ margin: 0; font-size: 1rem; }}
    .tabs {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    .tab-btn {{ padding: 8px 12px; border-radius: 8px; border: 1px solid var(--border); background: var(--card); color: var(--text); cursor: pointer; font-size: 0.84rem; white-space: nowrap; flex: 0 0 auto; }}
    .tab-btn.active {{ background: #0284c7; border-color: #0284c7; color: #fff; }}
    input, select {{ padding: 9px 10px; border-radius: 8px; border: 1px solid var(--border); background: var(--content); color: var(--text); font-size: 0.85rem; min-width: 0; max-width: 100%; }}
    .btn {{ padding: 9px 13px; border-radius: 8px; border: 0; background: #0284c7; color: #fff; font-size: 0.84rem; font-weight: 600; cursor: pointer; white-space: nowrap; }}
    .btn-green {{ background: #16a34a; }}
    .btn-outline {{ background: var(--content); border: 1px solid var(--border); color: var(--text); }}
    .form-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 8px; }}
    .table-wrap {{ overflow-x: auto; -webkit-overflow-scrolling: touch; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.83rem; min-width: 680px; }}
    th, td {{ text-align: left; padding: 8px; border-bottom: 1px solid var(--border); }}
    th {{ color: var(--muted); font-weight: 600; }}
    .badge {{ padding: 2px 8px; border-radius: 999px; font-size: 0.74rem; font-weight: 600; background: var(--content); border: 1px solid var(--border); }}
    .low {{ color: #fbbf24; border-color: #f59e0b; }}
    .ok {{ color: #4ade80; border-color: #22c55e; }}
    .qty-btn {{ width: 32px; height: 32px; border-radius: 7px; border: 1px solid var(--border); background: var(--content); color: var(--text); cursor: pointer; font-weight: 700; }}
    @media (max-width: 640px) {{
      body {{ padding: 10px 10px 78px; }}
      header {{ padding: 12px; gap: 8px; }}
      .kpis {{ grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }}
      .kpi {{ padding: 10px 11px; }}
      .kpi-val {{ font-size: 1.08rem; }}
      .tabs {{ flex-wrap: nowrap; overflow-x: auto; -webkit-overflow-scrolling: touch; scrollbar-width: none; padding-bottom: 4px; }}
      .tabs::-webkit-scrollbar {{ display: none; }}
      .panel {{ padding: 12px; }}
      .form-grid {{ grid-template-columns: 1fr; }}
    }}
    .quick-search-bar {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 10px 12px; display: flex; gap: 8px; align-items: center; }}
    .quick-search-bar input {{ flex: 1; min-width: 0; font-size: 0.9rem; }}
    .ops-search-fab {{ position: fixed; right: 14px; bottom: 16px; z-index: 35; background: linear-gradient(135deg, #0284c7, #16a34a); color: #fff; border: 2px solid #7dd3fc; border-radius: 999px; padding: 10px 16px; font-weight: 700; font-size: 0.85rem; cursor: pointer; box-shadow: 0 8px 22px rgba(2,132,199,0.42); display: inline-flex; align-items: center; gap: 6px; }}
    .qs-modal-bg {{ position: fixed; inset: 0; background: rgba(2,6,23,0.78); display: none; align-items: center; justify-content: center; padding: 12px; z-index: 60; }}
    .qs-modal-bg.open {{ display: flex; }}
    .qs-modal {{ background: var(--card); border: 1px solid var(--border); border-radius: 16px; width: 100%; max-width: 620px; max-height: 90vh; overflow: hidden; padding: 16px; display: flex; flex-direction: column; gap: 10px; }}
    .qs-modal > * {{ flex-shrink: 0; }}
    #quickSearchResults {{ flex: 1 1 auto; min-height: 160px; overflow-y: auto; padding-right: 2px; }}
    .qs-item {{ background: var(--content); border: 1px solid var(--border); border-radius: 12px; padding: 12px; display: flex; flex-direction: column; gap: 8px; flex-shrink: 0; }}
    .qs-head {{ display: flex; gap: 12px; align-items: flex-start; }}
    .qs-head img {{ width: 72px; height: 56px; object-fit: cover; border-radius: 8px; border: 1px solid var(--border); flex: 0 0 auto; background: #1e293b; }}
    .qs-meta-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); gap: 6px; font-size: 0.8rem; background: rgba(30,41,59,0.55); padding: 8px; border-radius: 8px; border: 1px solid var(--border); }}
    .qs-actions {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    .qs-chips {{ display: flex; flex-wrap: nowrap; gap: 6px; overflow-x: auto; -webkit-overflow-scrolling: touch; scrollbar-width: none; padding-bottom: 4px; flex: 0 0 auto; min-height: 36px; align-items: center; }}
    .qs-chips::-webkit-scrollbar {{ display: none; }}
    .qs-chip {{ background: var(--content); border: 1px solid var(--border); color: var(--text); border-radius: 999px; padding: 6px 11px; font-size: 0.76rem; font-weight: 600; white-space: nowrap; flex: 0 0 auto; cursor: pointer; }}
    .qs-chip.active {{ background: #0284c7; border-color: #38bdf8; color: #fff; }}
    .qs-alt-box {{ margin-top: 6px; padding-top: 8px; border-top: 1px dashed var(--border); display: flex; flex-direction: column; gap: 6px; }}
    .qs-alt-pill {{ background: rgba(2,132,199,0.14); border: 1px solid #0284c7; color: #bae6fd; border-radius: 8px; padding: 6px 9px; font-size: 0.76rem; text-align: left; cursor: pointer; display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
    .qs-alt-pill:hover {{ background: rgba(2,132,199,0.28); }}
    .num-in {{ width: 74px; padding: 4px 6px; }}
    .status-banner {{ padding: 10px 12px; border-radius: 10px; font-size: 0.85rem; font-weight: 600; margin-bottom: 10px; display: none; }}
    .status-banner.ok {{ display: block; background: rgba(34,197,94,0.16); border: 1px solid #22c55e; color: #86efac; }}
    .status-banner.err {{ display: block; background: rgba(239,68,68,0.16); border: 1px solid #ef4444; color: #fca5a5; }}
    .status-banner.info {{ display: block; background: rgba(56,189,248,0.16); border: 1px solid #38bdf8; color: #bae6fd; }}
    .invoice-sheet {{ background: #ffffff; color: #0f172a; border-radius: 12px; padding: 20px; border: 1px solid #cbd5e1; margin-top: 14px; }}
    .invoice-sheet table {{ color: #0f172a; min-width: 100%; }}
    .invoice-sheet th, .invoice-sheet td {{ border-bottom: 1px solid #e2e8f0; color: #0f172a; }}
    @media print {{
      body {{ background: #fff; padding: 0; }}
      header, .kpis, .tabs, .quick-search-bar, .ops-search-fab, .qs-modal-bg, #ordersPanel, #inventoryPanel, #alertsPanel, #teamPanel, .no-print {{ display: none !important; }}
      #billbookPanel {{ display: block !important; background: #fff; border: 0; padding: 0; }}
      .invoice-sheet {{ border: 0; margin: 0; padding: 0; }}
    }}
  </style>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <style id="proAdminTheme">
    :root {{
      --bg: #f1f5f9;
      --content: #ffffff;
      --card: #f8fafc;
      --border: #e2e8f0;
      --text: #0f172a;
      --muted: #475569;
      --primary: #0284c7;
      --primary-dark: #0369a1;
      --green: #16a34a;
      --red: #dc2626;
      --amber: #d97706;
      --sidebar-bg: #0f172a;
      --sidebar-border: #1e293b;
    }}
    * {{ box-sizing: border-box; }}
    html, body {{ margin: 0; padding: 0; background: var(--bg); color: var(--text); font-family: 'Plus Jakarta Sans', 'Noto Sans Devanagari', system-ui, -apple-system, sans-serif; max-width: 100%; overflow-x: hidden; }}
    body {{ padding: 0 0 84px; }}
    .sub {{ color: var(--muted); font-size: 0.82rem; line-height: 1.45; }}
    .login-card {{
      max-width: 440px; margin: 36px auto; background: #fff; border: 1px solid var(--border);
      border-radius: 18px; padding: 26px 24px; box-shadow: 0 18px 40px rgba(15,23,42,0.08);
    }}
    .login-card h1 {{ margin: 0 0 6px; font-size: 1.38rem; font-weight: 800; text-align: center; color: #0f172a; }}
    .login-brand-pill {{
      display: inline-flex; align-items: center; gap: 6px; background: #e0f2fe; color: #0369a1;
      padding: 4px 12px; border-radius: 999px; font-size: 0.72rem; font-weight: 700; margin: 0 auto 10px;
    }}
    .divider {{ color: var(--muted); font-size: 0.74rem; font-weight: 700; letter-spacing: 0.05em; text-align: center; margin: 16px 0 10px; }}
    input, select, textarea {{
      background: #fff; color: #0f172a; border: 1px solid #cbd5e1; border-radius: 10px;
      padding: 9px 11px; font-size: 0.86rem; font-family: inherit; max-width: 100%;
    }}
    input:focus, select:focus, textarea:focus {{ outline: 2px solid rgba(2,132,199,0.22); border-color: var(--primary); }}
    .btn {{
      background: var(--primary); color: #fff; border: 0; border-radius: 9px; padding: 8px 13px;
      font-size: 0.82rem; font-weight: 700; cursor: pointer; display: inline-flex; align-items: center; justify-content: center; gap: 6px;
      text-decoration: none; white-space: nowrap; transition: background 0.15s, transform 0.1s;
    }}
    .btn:hover {{ background: var(--primary-dark); }}
    .btn-green {{ background: var(--green); color: #fff; }}
    .btn-green:hover {{ background: #15803d; }}
    .btn-red {{ background: var(--red); color: #fff; }}
    .btn-red:hover {{ background: #b91c1c; }}
    .btn-outline {{ background: #fff; color: #0f172a; border: 1px solid #cbd5e1; }}
    .btn-outline:hover {{ background: #f8fafc; border-color: #94a3b8; }}
    .admin-shell {{ display: flex; min-height: 100vh; width: 100%; max-width: 100%; align-items: stretch; }}
    .admin-sidebar {{
      width: 262px; flex: 0 0 262px; background: var(--sidebar-bg); color: #e2e8f0;
      border-right: 1px solid var(--sidebar-border); display: flex; flex-direction: column;
      padding: 18px 14px; position: sticky; top: 0; height: 100vh; overflow: hidden; z-index: 50;
    }}
    .side-brand {{ flex: 0 0 auto; padding-bottom: 14px; border-bottom: 1px solid var(--sidebar-border); margin-bottom: 14px; }}
    .side-brand-title {{ font-size: 1.05rem; font-weight: 800; color: #fff; letter-spacing: -0.01em; }}
    .side-brand-sub {{ font-size: 0.74rem; color: #94a3b8; margin-top: 2px; }}
    .side-badges {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 9px; }}
    .side-role-pill {{ background: rgba(56,189,248,0.16); color: #38bdf8; border: 1px solid rgba(56,189,248,0.35); border-radius: 999px; padding: 3px 9px; font-size: 0.7rem; font-weight: 800; }}
    .side-sync-pill {{ background: rgba(34,197,94,0.16); color: #4ade80; border: 1px solid rgba(34,197,94,0.3); border-radius: 999px; padding: 3px 9px; font-size: 0.7rem; font-weight: 700; }}
    .side-group {{ margin-bottom: 14px; }}
    .side-group-label {{ font-size: 0.67rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.08em; color: #64748b; padding: 0 10px 6px; }}
    .side-nav {{ display: flex; flex-direction: column; gap: 3px; flex: 1 1 auto; min-height: 0; overflow-y: auto; padding-right: 2px; }}
    .tab-btn {{
      width: 100%; text-align: left; background: transparent; color: #cbd5e1; border: 0;
      border-radius: 10px; padding: 9px 11px; font-size: 0.83rem; font-weight: 600;
      cursor: pointer; display: flex; align-items: center; gap: 9px; transition: background 0.15s, color 0.15s;
    }}
    .tab-btn:hover {{ background: rgba(255,255,255,0.08); color: #fff; }}
    .tab-btn.active {{ background: linear-gradient(135deg, #0284c7, #0369a1); color: #fff; font-weight: 700; box-shadow: 0 4px 12px rgba(2,132,199,0.28); }}
    .side-footer {{ flex: 0 0 auto; margin-top: 8px; padding-top: 12px; border-top: 1px solid var(--sidebar-border); display: flex; flex-direction: column; gap: 8px; }}
    .admin-main {{ flex: 1 1 auto; min-width: 0; width: 100%; max-width: 100%; padding: 16px 22px 48px; display: flex; flex-direction: column; gap: 14px; }}
    .admin-topbar {{
      background: #fff; border: 1px solid var(--border); border-radius: 14px; padding: 12px 16px;
      display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap;
      box-shadow: 0 2px 8px rgba(15,23,42,0.03);
    }}
    .topbar-left {{ display: flex; align-items: center; gap: 10px; min-width: 0; }}
    .topbar-left h1 {{ margin: 0; font-size: 1.15rem; font-weight: 800; color: #0f172a; line-height: 1.25; }}
    .topbar-actions {{ display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }}
    .mobile-menu-btn {{ display: none; background: #0f172a; color: #fff; border: 0; border-radius: 9px; padding: 8px 11px; font-size: 0.9rem; font-weight: 700; cursor: pointer; }}
    .mobile-nav-strip {{ display: none; gap: 6px; overflow-x: auto; -webkit-overflow-scrolling: touch; scrollbar-width: none; padding: 2px 0 4px; }}
    .mobile-nav-strip::-webkit-scrollbar {{ display: none; }}
    .mob-pill {{ flex: 0 0 auto; white-space: nowrap; background: #fff; color: #334155; border: 1px solid #cbd5e1; border-radius: 999px; padding: 7px 13px; font-size: 0.78rem; font-weight: 700; cursor: pointer; }}
    .mob-pill.active {{ background: #0f172a; color: #fff; border-color: #0f172a; }}
    .sidebar-backdrop {{ display: none; position: fixed; inset: 0; background: rgba(15,23,42,0.55); z-index: 45; }}
    .sidebar-backdrop.open {{ display: block; }}
    .quick-search-bar {{ background: #fff; border: 1px solid var(--border); border-radius: 12px; padding: 8px 10px; display: flex; gap: 8px; align-items: center; }}
    .quick-search-bar input {{ flex: 1; min-width: 0; border: 0; background: transparent; padding: 6px 6px; }}
    .quick-search-bar input:focus {{ outline: none; }}
    .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; }}
    .kpi, .kpi-card {{ background: #fff; border: 1px solid var(--border); border-radius: 13px; padding: 12px 14px; box-shadow: 0 1px 4px rgba(15,23,42,0.03); }}
    .kpi .label, .kpi-label {{ font-size: 0.72rem; font-weight: 700; color: var(--muted); text-transform: uppercase; letter-spacing: 0.03em; }}
    .kpi .val, .kpi-val {{ font-size: 1.2rem; font-weight: 800; color: #0f172a; margin-top: 4px; }}
    .panel {{ background: #fff; border: 1px solid var(--border); border-radius: 16px; padding: 18px; box-shadow: 0 2px 10px rgba(15,23,42,0.03); min-width: 0; }}
    .panel-head {{ display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; margin-bottom: 14px; padding-bottom: 10px; border-bottom: 1px solid var(--border); }}
    .panel-head h2 {{ margin: 0; font-size: 1.08rem; font-weight: 800; color: #0f172a; }}
    .cms-section-list {{ display: flex; flex-direction: column; gap: 14px; }}
    .cms-card {{ background: #f8fafc; border: 1px solid var(--border); border-radius: 13px; padding: 15px; }}
    .cms-card-head {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 12px; flex-wrap: wrap; }}
    .cms-card-head h3 {{ margin: 0; font-size: 0.94rem; font-weight: 800; color: #0f172a; display: flex; align-items: center; gap: 8px; }}
    .cms-step-badge {{ background: #0f172a; color: #fff; width: 22px; height: 22px; border-radius: 6px; display: inline-flex; align-items: center; justify-content: center; font-size: 0.74rem; font-weight: 800; }}
    .cms-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 12px; }}
    .field-grp {{ display: flex; flex-direction: column; gap: 5px; min-width: 0; }}
    .field-grp.full {{ grid-column: 1 / -1; }}
    .field-grp label {{ font-size: 0.76rem; font-weight: 700; color: #334155; }}
    .toggle-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 10px; }}
    .toggle-card {{
      background: #fff; border: 1px solid var(--border); border-radius: 11px; padding: 11px 13px;
      display: flex; justify-content: space-between; align-items: center; gap: 10px; cursor: pointer;
    }}
    .toggle-card input[type="checkbox"] {{ width: 19px; height: 19px; accent-color: var(--primary); flex-shrink: 0; cursor: pointer; }}
    .banner-preview-row {{ display: flex; gap: 10px; align-items: center; flex-wrap: wrap; margin-top: 6px; }}
    .banner-preview-thumb {{ width: 128px; height: 58px; object-fit: cover; border-radius: 8px; border: 1px solid var(--border); background: #fff; }}
    .cms-sticky-bar {{
      margin-top: 14px; padding-top: 12px; border-top: 1px solid var(--border);
      display: flex; gap: 9px; flex-wrap: wrap; align-items: center; justify-content: space-between;
    }}
    .form-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 9px; }}
    .inv-chips-row {{ display: flex; flex-wrap: nowrap; overflow-x: auto; gap: 6px; padding: 4px 0 8px; scrollbar-width: none; -webkit-overflow-scrolling: touch; }}
    .inv-chips-row::-webkit-scrollbar {{ display: none; }}
    .inv-cat-pill {{
      flex: 0 0 auto; white-space: nowrap; background: #f8fafc; color: #334155;
      border: 1px solid #cbd5e1; border-radius: 999px; padding: 5px 11px;
      font-size: 0.76rem; font-weight: 700; cursor: pointer;
    }}
    .inv-cat-pill.active {{ background: #0f172a; color: #fff; border-color: #0f172a; }}
    .inv-sub-pill {{
      flex: 0 0 auto; white-space: nowrap; background: #eff6ff; color: #0369a1;
      border: 1px solid #bae6fd; border-radius: 999px; padding: 4px 10px;
      font-size: 0.73rem; font-weight: 700; cursor: pointer;
    }}
    .inv-sub-pill.active {{ background: #0284c7; color: #fff; border-color: #0284c7; }}
    .inv-group-row td {{
      background: #f1f5f9; color: #0f172a; font-weight: 800; font-size: 0.79rem;
      padding: 8px 10px; border-top: 2px solid #cbd5e1; border-bottom: 1px solid #cbd5e1;
    }}
    .inv-sub-badge {{
      display: inline-block; margin-top: 2px; background: #e0f2fe; color: #0369a1;
      padding: 1px 7px; border-radius: 999px; font-size: 0.69rem; font-weight: 700;
    }}
    .table-wrap {{ width: 100%; overflow-x: auto; border: 1px solid var(--border); border-radius: 12px; background: #fff; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.82rem; color: #0f172a; }}
    th {{ background: #f8fafc; color: #334155; font-weight: 700; text-align: left; padding: 10px; border-bottom: 1px solid var(--border); white-space: nowrap; }}
    td {{ padding: 9px 10px; border-bottom: 1px solid #f1f5f9; vertical-align: middle; }}
    .badge {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 0.72rem; font-weight: 700; background: #f1f5f9; color: #334155; border: 1px solid #cbd5e1; }}
    .badge.ok {{ background: #dcfce7; color: #166534; border-color: #86efac; }}
    .badge.low {{ background: #fee2e2; color: #991b1b; border-color: #fca5a5; }}
    .status-banner {{ padding: 10px 13px; border-radius: 10px; font-size: 0.84rem; font-weight: 600; margin-bottom: 12px; display: none; }}
    .status-banner.ok {{ display: block; background: #dcfce7; border: 1px solid #86efac; color: #166534; }}
    .status-banner.err {{ display: block; background: #fee2e2; border: 1px solid #fca5a5; color: #991b1b; }}
    .status-banner.info {{ display: block; background: #e0f2fe; border: 1px solid #7dd3fc; color: #075985; }}
    .qty-btn {{ background: #f1f5f9; color: #0f172a; border: 1px solid #cbd5e1; border-radius: 6px; padding: 3px 8px; font-weight: 700; cursor: pointer; }}
    .num-in {{ width: 78px; padding: 5px 7px; font-size: 0.8rem; }}
    .desc-in {{ width: 190px; min-width: 150px; padding: 5px 7px; font-size: 0.78rem; }}
    .ops-search-fab {{
      position: fixed; right: 16px; bottom: 16px; z-index: 35; background: #0f172a; color: #fff;
      border: 2px solid #38bdf8; border-radius: 999px; padding: 10px 16px; font-weight: 800; font-size: 0.82rem;
      cursor: pointer; box-shadow: 0 8px 22px rgba(15,23,42,0.28);
    }}
    .qs-modal-bg {{ position: fixed; inset: 0; background: rgba(15,23,42,0.72); display: none; align-items: center; justify-content: center; padding: 12px; z-index: 60; }}
    .qs-modal-bg.open {{ display: flex; }}
    .qs-modal {{
      background: #fff; color: #0f172a; border: 1px solid var(--border); border-radius: 16px;
      max-width: 680px; width: 100%; max-height: 90vh; overflow-y: auto; padding: 18px; display: flex; flex-direction: column; gap: 10px;
    }}
    .qs-chips {{ display: flex; gap: 6px; flex-wrap: nowrap; overflow-x: auto; padding: 2px 0; scrollbar-width: none; }}
    .qs-chips::-webkit-scrollbar {{ display: none; }}
    .qs-chip {{
      flex: 0 0 auto; white-space: nowrap; height: 36px; display: inline-flex; align-items: center;
      padding: 0 12px; border-radius: 999px; border: 1px solid #cbd5e1; background: #f8fafc; color: #334155; font-size: 0.78rem; font-weight: 700; cursor: pointer;
    }}
    .qs-chip.active {{ background: #0f172a; color: #fff; border-color: #0f172a; }}
    .qs-item {{ background: #f8fafc; border: 1px solid var(--border); border-radius: 12px; padding: 12px; display: flex; flex-direction: column; gap: 8px; }}
    .qs-head {{ display: flex; gap: 10px; align-items: center; }}
    .qs-head img {{ width: 58px; height: 58px; object-fit: cover; border-radius: 9px; border: 1px solid var(--border); background: #fff; flex-shrink: 0; }}
    .qs-meta-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(110px, 1fr)); gap: 8px; background: #fff; padding: 8px 10px; border-radius: 9px; border: 1px solid var(--border); font-size: 0.8rem; }}
    .qs-actions {{ display: flex; gap: 6px; flex-wrap: wrap; }}
    .qs-alt-box {{ margin-top: 6px; padding-top: 8px; border-top: 1px dashed #cbd5e1; display: flex; flex-direction: column; gap: 5px; }}
    .qs-alt-pill {{ background: #fff; border: 1px solid #cbd5e1; border-radius: 8px; padding: 6px 10px; display: flex; justify-content: space-between; align-items: center; gap: 8px; cursor: pointer; font-size: 0.78rem; color: #0f172a; }}
    @media (max-width: 960px) {{
      .admin-shell {{ flex-direction: column; }}
      .admin-sidebar {{ position: fixed; left: 0; top: 0; bottom: 0; transform: translateX(-105%); transition: transform 0.22s ease; height: 100dvh; z-index: 55; }}
      .admin-sidebar.open {{ transform: translateX(0); }}
      .mobile-menu-btn {{ display: inline-flex; align-items: center; }}
      .mobile-nav-strip {{ display: flex; }}
      .admin-main {{ padding: 10px 10px 76px; gap: 10px; }}
      .admin-topbar {{ padding: 10px 12px; }}
      .topbar-left h1 {{ font-size: 1rem; }}
      .panel {{ padding: 12px; border-radius: 13px; }}
      .kpis {{ grid-template-columns: repeat(2, 1fr); gap: 8px; }}
      .form-grid {{ grid-template-columns: 1fr; }}
      .cms-grid {{ grid-template-columns: 1fr; }}
      .toggle-grid {{ grid-template-columns: 1fr; }}
      .login-card {{ margin: 16px 12px; padding: 20px 16px; }}
    }}
    @media print {{
      .admin-sidebar, .admin-topbar, .mobile-nav-strip, .quick-search-bar, .kpis, .ops-search-fab, .qs-modal-bg,
      #ordersPanel, #inventoryPanel, #alertsPanel, #visitorsPanel, #reviewsPanel, #teamPanel, #cmsProfilePanel, #cmsVisualsPanel, #cmsSectionsPanel, .no-print {{ display: none !important; }}
      .admin-main {{ padding: 0 !important; }}
      #billbookPanel {{ display: block !important; background: #fff; border: 0; padding: 0; box-shadow: none; }}
      .invoice-sheet {{ border: 0; margin: 0; padding: 0; }}
    }}
  </style>
</head>
<body>
  <div id="loginView" class="login-card">
    <div style="text-align:center;">
      <span class="login-brand-pill">SS Admin &amp; Website CMS</span>
    </div>
    <h1>{shop_name}</h1>
    <p class="sub" style="text-align:center;">Sign in for Cloud Sync (Live Website + Inventory + Bills) or unlock Offline Demo Mode</p>

    <div style="margin-top:16px;display:flex;flex-direction:column;gap:8px;">
      <button id="googleSignInBtn" class="btn" type="button" style="width:100%;">Sign in with Google (Cloud Sync)</button>
      <form id="emailLoginForm" style="display:flex;flex-direction:column;gap:8px;margin-top:6px;">
        <input id="emailIn" type="email" placeholder="Staff / Manager / Owner Email" required />
        <input id="passIn" type="password" placeholder="Password" required />
        <button class="btn btn-green" type="submit">Sign in with Email (Cloud Sync)</button>
      </form>
    </div>

    <div class="divider">OR OFFLINE / DEMO PIN</div>

    <form id="pinLoginForm">
      <input id="pinInput" class="pin-input" type="password" inputmode="numeric" pattern="[0-9]{{6}}" maxlength="6" placeholder="••••••" required style="width:100%;text-align:center;font-size:1.15rem;letter-spacing:0.3em;margin-bottom:8px;" />
      <button class="btn btn-outline" type="submit" style="width:100%;">Unlock Local Demo Mode (6-Digit PIN)</button>
    </form>
    <p id="loginErr" style="color:var(--red);font-size:0.82rem;margin:10px 0 0;min-height:18px;text-align:center;"></p>
  </div>

  <div id="sidebarBackdrop" class="sidebar-backdrop"></div>
  <div id="appView" class="admin-shell" style="display:none;">
    <aside id="adminSidebar" class="admin-sidebar">
      <div class="side-brand">
        <div class="side-brand-title" id="sidebarShopTitle">{shop_name}</div>
        <div class="side-brand-sub">Admin Console &amp; Store CMS</div>
        <div class="side-badges">
          <span id="roleBadge" class="side-role-pill">OWNER VIEW</span>
          <span id="syncModePill" class="side-sync-pill">LOCAL DEMO</span>
        </div>
      </div>

      <nav class="side-nav" id="tabBar">
        <div class="side-group">
          <div class="side-group-label">Daily Operations</div>
          <button class="tab-btn active" type="button" data-tab="orders"><span>📊</span><span>Orders &amp; Quick Sale</span></button>
          <button class="tab-btn" type="button" id="billTabBtn" data-tab="billbook" style="display:none;"><span>🧾</span><span>Bill Book / GST</span></button>
          <button class="tab-btn" type="button" data-tab="alerts"><span>⚠️</span><span>Low-Stock Alerts</span></button>
        </div>

        <div class="side-group" id="cmsNavGroup" style="display:none;">
          <div class="side-group-label">Website &amp; Profile CMS</div>
          <button class="tab-btn" type="button" id="cmsProfileTabBtn" data-tab="cms_profile"><span>🏪</span><span>Shop Profile &amp; UPI</span></button>
          <button class="tab-btn" type="button" id="cmsVisualsTabBtn" data-tab="cms_visuals"><span>🎨</span><span>Banners, Trust &amp; Links</span></button>
          <button class="tab-btn" type="button" id="cmsSectionsTabBtn" data-tab="cms_sections"><span>🧩</span><span>Website Sections</span></button>
        </div>

        <div class="side-group">
          <div class="side-group-label">Catalog Management</div>
          <button class="tab-btn" type="button" data-tab="inventory"><span>📦</span><span>Catalog, Rates &amp; Delete</span></button>
        </div>

        <div class="side-group">
          <div class="side-group-label">Insights &amp; Access</div>
          <button class="tab-btn" type="button" id="visitorsTabBtn" data-tab="visitors" style="display:none;"><span>📍</span><span>Visitors &amp; Geo</span></button>
          <button class="tab-btn" type="button" id="reviewsTabBtn" data-tab="reviews" style="display:none;"><span>⭐</span><span>Reviews &amp; Shop Code</span></button>
          <button class="tab-btn" type="button" id="teamTabBtn" data-tab="team" style="display:none;"><span>🔐</span><span>Team &amp; Role PINs</span></button>
        </div>
      </nav>

      <div class="side-footer">
        <a class="btn btn-outline" href="../" target="_blank" rel="noopener" style="width:100%;background:#1e293b;color:#f8fafc;border-color:#334155;">Open Live Website ↗</a>
        <button id="logoutBtn" class="btn btn-red" type="button" style="width:100%;">Lock / Sign Out</button>
      </div>
    </aside>

    <main class="admin-main">
      <header class="admin-topbar">
        <div class="topbar-left">
          <button type="button" id="mobileMenuBtn" class="mobile-menu-btn" aria-label="Toggle Menu">☰ Menu</button>
          <div style="min-width:0;">
            <h1 id="activeSectionTitle">Orders &amp; Quick Sale</h1>
            <p class="sub" id="roleSubtitle" style="margin:2px 0 0;">Sync Status{wa_label}{gstin_label}</p>
          </div>
        </div>
        <div class="topbar-actions">
          <button id="openQuickSearchBtn" class="btn" type="button" style="background:#0f766e;">Search SKU / Price</button>
          <button id="syncLocalEditsBtn" class="btn btn-green" type="button" style="display:none;">Push Local Edits</button>
          <button id="seedCloudBtn" class="btn btn-outline" type="button" style="display:none;">Sync Catalog</button>
          <a class="btn btn-outline" href="../" target="_blank" rel="noopener">Storefront ↗</a>
        </div>
      </header>

      <div class="mobile-nav-strip" id="mobileNavStrip">
        <button class="mob-pill active" type="button" data-tab="orders">📊 Orders</button>
        <button class="mob-pill" type="button" id="mobBillBtn" data-tab="billbook" style="display:none;">🧾 Bills</button>
        <button class="mob-pill" type="button" id="mobCmsProfileBtn" data-tab="cms_profile" style="display:none;">🏪 Profile</button>
        <button class="mob-pill" type="button" id="mobCmsVisualsBtn" data-tab="cms_visuals" style="display:none;">🎨 Banners</button>
        <button class="mob-pill" type="button" id="mobCmsSectionsBtn" data-tab="cms_sections" style="display:none;">🧩 Sections</button>
        <button class="mob-pill" type="button" data-tab="inventory">📦 Catalog</button>
        <button class="mob-pill" type="button" data-tab="alerts">⚠️ Alerts</button>
        <button class="mob-pill" type="button" id="mobVisitorsBtn" data-tab="visitors" style="display:none;">📍 Visitors</button>
        <button class="mob-pill" type="button" id="mobReviewsBtn" data-tab="reviews" style="display:none;">⭐ Reviews</button>
        <button class="mob-pill" type="button" id="mobTeamBtn" data-tab="team" style="display:none;">🔐 Team</button>
      </div>

      <form id="globalSearchForm" class="quick-search-bar">
        <input id="globalSearchInput" type="search" placeholder="Instant lookup: SKU (SS-SEC-001), product name, or budget (2000, under 5000)..." autocomplete="off" />
        <button class="btn btn-green" type="submit">Search</button>
      </form>

      <section class="kpis" id="kpiGrid"></section>

      <section class="panel" id="ordersPanel">
        <div class="panel-head">
          <h2>Orders &amp; Counter / Online Sales</h2>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <select id="ordChannelFilter">
              <option value="ALL">Filter: All Sales (Online + Offline)</option>
              <option value="Online">Online Sales Only</option>
              <option value="Offline">Offline Counter Sales Only</option>
            </select>
            <button class="btn btn-outline" id="exportOrdersBtn" type="button">Export Orders Excel (.xlsx)</button>
          </div>
        </div>
        <form id="orderForm" class="form-grid" style="margin-bottom:10px;">
          <select id="ordSku" required></select>
          <input id="ordQty" type="number" min="1" value="1" placeholder="Qty" required />
          <input id="ordCust" type="text" placeholder="Customer Name" required />
          <input id="ordCustPhone" type="tel" placeholder="Customer Mobile (Optional)" />
          <input id="ordCustEmail" type="email" placeholder="Customer Email (Order Tracking)" />
          <input id="ordArea" type="text" placeholder="Area (Belsand, Sitamarhi...)" required />
          <select id="ordChannel">
            <option value="Offline">Sale: Offline (Counter / Shop)</option>
            <option value="Online">Sale: Online (WhatsApp / Site)</option>
          </select>
          <select id="ordPay">
            <option value="Online / UPI">Pay: Online / UPI</option>
            <option value="Cash">Pay: Cash</option>
            <option value="Split (2-Part)">Pay: 2-Part Split (Cash + Online)</option>
          </select>
          <input id="ordRefIn" type="text" placeholder="UPI Ref / Note (Optional)" />
          <select id="ordStatus">
            <option value="New Order">New Order</option>
            <option value="Paid / Confirmed">Paid / Confirmed</option>
            <option value="Site Survey / Installation">Site Survey / Installation</option>
            <option value="Installation Scheduled">Installation Scheduled</option>
            <option value="Out for Delivery">Out for Delivery</option>
            <option value="Delivered / Sold">Delivered / Sold</option>
            <option value="Pending">Pending</option>
            <option value="Rejected / Cancelled">Rejected / Cancelled</option>
          </select>
          <button class="btn btn-green" type="submit">+ Log Sale / Order</button>
        </form>
        <div id="ordSplitBox" style="display:none;margin-bottom:12px;padding:10px;border:1px solid var(--border);border-radius:10px;background:var(--card);gap:8px;flex-wrap:wrap;align-items:center;">
          <strong style="font-size:0.82rem;color:var(--primary);">2-Part Cash Collection:</strong>
          <label style="font-size:0.8rem;">Cash Rs. <input id="ordCashIn" type="number" min="0" step="1" value="0" style="width:110px;margin-left:4px;" /></label>
          <label style="font-size:0.8rem;">Online / UPI Rs. <input id="ordOnlineIn" type="number" min="0" step="1" value="0" style="width:110px;margin-left:4px;" /></label>
          <span id="ordSplitHint" style="font-size:0.78rem;color:var(--muted);"></span>
        </div>
        <div class="table-wrap">
          <table>
            <thead><tr><th>Date</th><th>Channel</th><th>Item</th><th>Qty</th><th>Customer &amp; Area</th><th>Collection Mode</th><th>Amount</th><th>Status</th></tr></thead>
            <tbody id="ordersBody"></tbody>
          </table>
        </div>
      </section>

    <section class="panel" id="inventoryPanel" style="display:none;">
      <div class="panel-head">
        <div>
          <h2>Product Catalog, Rates &amp; Stock <span id="invRoleTag" class="badge" style="margin-left:6px;"></span></h2>
          <p class="sub" style="margin:2px 0 0;">Search, add items, edit descriptions/prices/photos, import CSV, or delete discontinued SKUs</p>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;">
          <input id="invSearch" type="search" placeholder="Search SKU, item, brand, sub-category..." style="min-width:190px;" />
          <select id="invCatFilter"><option value="">All Categories</option></select>
          <select id="invSubCatFilter"><option value="">All Sub-Categories</option></select>
          <a class="btn btn-outline" href="../index.html" target="_blank" rel="noopener">Open Storefront ↗</a>
          <label class="btn btn-green" id="importInvLabel" style="display:none;cursor:pointer;">Import Excel / CSV<input id="importInvInput" type="file" accept=".xlsx,.xls,.csv,text/csv,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,application/vnd.ms-excel" style="display:none;" /></label>
          <button class="btn btn-outline" id="exportInvBtn" type="button">Export Inventory Excel (.xlsx)</button>
        </div>
      </div>
      <div id="invCatChips" class="inv-chips-row"></div>
      <div id="invSubCatChips" class="inv-chips-row" style="padding-top:0;margin-bottom:8px;"></div>
      <div id="invBanner" class="status-banner"></div>
      <form id="addProductForm" class="form-grid" style="display:none;margin-bottom:14px;padding:14px;border:1px solid var(--border);border-radius:12px;background:var(--card);">
        <input id="newSku" type="text" placeholder="SKU (e.g. SS-NEW-001)" required />
        <input id="newName" type="text" placeholder="Product Name" required />
        <input id="newBrand" type="text" placeholder="Brand (e.g. CP Plus)" required />
        <select id="newCat">
          <option value="Security &amp; Surveillance">Security &amp; Surveillance</option>
          <option value="Networking &amp; Internet Devices">Networking &amp; Internet Devices</option>
          <option value="Smart Home Automation">Smart Home Automation</option>
          <option value="Home Appliances &amp; Power Backup">Home Appliances &amp; Power Backup</option>
          <option value="Furniture &amp; Steel Almirah">Furniture &amp; Steel Almirah</option>
          <option value="Electronics &amp; Accessories">Electronics &amp; Accessories</option>
        </select>
        <input id="newDesc" type="text" maxlength="600" placeholder="Customer Description (Optional)" />
        <input id="newCost" type="number" min="0" placeholder="Cost Price (Optional)" />
        <input id="newMrp" type="number" min="0" placeholder="MRP (Blank = Ask Rate)" />
        <input id="newDisc" type="number" min="0" max="100" value="0" placeholder="Disc % (Optional)" />
        <input id="newQty" type="number" min="0" value="5" placeholder="Stock Qty" required />
        <input id="newImgFile" type="file" accept="image/*" title="Optional Product Photo" />
        <button class="btn btn-green" type="submit">+ Add Product</button>
      </form>
      <div class="table-wrap">
        <table>
          <thead id="invHead"></thead>
          <tbody id="invBody"></tbody>
        </table>
      </div>
    </section>

    <section class="panel" id="alertsPanel" style="display:none;">
      <div class="panel-head">
        <h2>Low-Stock Reorder Alerts (Buffer &lt;= {buffer_max} pcs)</h2>
        <button class="btn btn-outline" id="resetDemoBtn">Reset Local Demo</button>
      </div>
      <div id="alertsList"></div>
    </section>

    <section class="panel" id="billbookPanel" style="display:none;">
      <div class="no-print">
        <div class="panel-head">
          <h2>Bill Book &amp; GST Tax Invoice</h2>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button class="btn btn-outline" id="exportBillsBtn" type="button">Export Bill Book Excel (.xlsx)</button>
          </div>
        </div>
        <div id="billBanner" class="status-banner"></div>
        <div class="form-grid" style="margin-bottom:10px;">
          <input id="billNoIn" type="text" placeholder="Bill No (e.g. SSE-2026-001)" required />
          <input id="billDateIn" type="date" required />
          <select id="billChannel"><option value="Offline">Sale: Offline (Counter)</option><option value="Online">Sale: Online (WhatsApp / Site)</option></select>
          <input id="billCustIn" type="text" placeholder="Customer Name" required />
          <input id="billPhoneIn" type="tel" placeholder="Customer Mobile" />
          <input id="billAreaIn" type="text" placeholder="Village / Address" />
          <input id="billGstinIn" type="text" placeholder="Customer GSTIN (Optional)" />
          <select id="billTaxMode"><option value="INCLUSIVE">GST Mode: Inclusive in Price</option><option value="EXCLUSIVE">GST Mode: Add GST Extra</option></select>
          <select id="billPayMode"><option value="Online / UPI">Pay: Online / UPI</option><option value="Cash">Pay: Cash</option><option value="Split (2-Part)">Pay: 2-Part Split (Cash + Online)</option></select>
          <select id="billPayStatus"><option value="Paid">Payment: Paid</option><option value="Pending">Payment: Pending</option></select>
          <input id="billRefIn" type="text" placeholder="UPI Ref / UTR (Optional)" />
        </div>
        <div id="billSplitBox" style="display:none;margin-bottom:10px;padding:10px;border:1px solid var(--border);border-radius:10px;background:var(--content);gap:8px;flex-wrap:wrap;align-items:center;">
          <strong style="font-size:0.82rem;color:var(--primary);">Bill 2-Part Split Payment:</strong>
          <label style="font-size:0.8rem;">Cash Rs. <input id="billCashIn" type="number" min="0" step="1" value="0" style="width:110px;margin-left:4px;" /></label>
          <label style="font-size:0.8rem;">Online / UPI Rs. <input id="billOnlineIn" type="number" min="0" step="1" value="0" style="width:110px;margin-left:4px;" /></label>
          <span id="billSplitHint" style="font-size:0.78rem;color:var(--muted);"></span>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;">
          <select id="billSkuSelect" style="flex:1;min-width:220px;"></select>
          <input id="billQtyIn" type="number" min="1" value="1" style="width:76px;" />
          <button id="billAddLineBtn" class="btn" type="button">+ Add Item to Bill</button>
          <button id="billSaveBtn" class="btn btn-green" type="button">Save Bill</button>
          <button id="billPdfBtn" class="btn" type="button">Download PDF</button>
          <button id="billSharePdfBtn" class="btn btn-green" type="button">Share PDF (WhatsApp)</button>
          <button id="billPrintBtn" class="btn btn-outline" type="button">Print View</button>
          <button id="billWaBtn" class="btn btn-outline" type="button">WhatsApp Text</button>
        </div>
      </div>

      <div class="invoice-sheet" id="invoicePreview">
        <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px;border-bottom:2px solid #0f172a;padding-bottom:10px;">
          <div>
            <div style="font-size:1.2rem;font-weight:800;">{shop_name}</div>
            <div style="font-size:0.8rem;color:#334155;">{address_esc}</div>
            <div style="font-size:0.8rem;color:#334155;">Phone/WhatsApp: {wa_esc} | GSTIN: <strong>{gstin_esc}</strong> | UPI: {upi_esc}</div>
          </div>
          <div style="text-align:right;font-size:0.84rem;">
            <div style="font-weight:800;font-size:1rem;">TAX INVOICE / BILL</div>
            <div>Bill No: <strong id="pvBillNo">-</strong></div>
            <div>Date: <strong id="pvBillDate">-</strong> | <span id="pvSaleChannel">Offline</span></div>
            <div>Status: <strong id="pvPayStatus">-</strong> (<span id="pvPayMode">Online / UPI</span>)</div>
          </div>
        </div>
        <div style="padding:8px 0;font-size:0.84rem;border-bottom:1px solid #cbd5e1;">
          <strong>Billed To:</strong> <span id="pvCust">-</span> | <strong>Mobile:</strong> <span id="pvPhone">-</span> | <strong>Address:</strong> <span id="pvArea">-</span> <span id="pvCustGstin"></span>
          <div id="pvPaySplitLine" style="margin-top:4px;font-size:0.8rem;color:#334155;"></div>
        </div>
        <table style="margin-top:8px;">
          <thead><tr><th>#</th><th>Item &amp; HSN</th><th>Qty</th><th>Rate</th><th>GST %</th><th>Tax</th><th>Total</th><th class="no-print"></th></tr></thead>
          <tbody id="billLinesBody"></tbody>
        </table>
        <div style="display:flex;justify-content:flex-end;margin-top:10px;font-size:0.88rem;">
          <div style="min-width:240px;line-height:1.7;">
            <div style="display:flex;justify-content:space-between;"><span>Taxable Value:</span><strong id="pvSub">Rs. 0</strong></div>
            <div style="display:flex;justify-content:space-between;"><span>CGST + SGST:</span><strong id="pvTax">Rs. 0</strong></div>
            <div style="display:flex;justify-content:space-between;font-size:1.05rem;border-top:2px solid #0f172a;padding-top:4px;"><span>Grand Total:</span><strong id="pvGrand">Rs. 0</strong></div>
          </div>
        </div>
      </div>

      <div class="no-print" style="margin-top:16px;">
        <h3 style="margin:0 0 8px;font-size:0.95rem;">Saved Bill Book History</h3>
        <div class="table-wrap">
          <table>
            <thead><tr><th>Bill No</th><th>Date</th><th>Channel</th><th>Customer</th><th>Collection</th><th>Grand Total</th><th>Status</th><th>Action</th></tr></thead>
            <tbody id="billsHistoryBody"></tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="panel" id="visitorsPanel" style="display:none;">
      <div class="panel-head">
        <h2>Website Visitor Geo-Location &amp; IP Sync</h2>
        <button class="btn btn-outline" id="exportVisitorsBtn" type="button">Export Visitors Excel (.xlsx)</button>
      </div>
      <p class="sub" style="margin-bottom:10px;">Shows Storefront visitors' approximate City/PIN &amp; IP (or exact GPS Map link when shared by customer).</p>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Date</th><th>City / PIN</th><th>State &amp; Country</th><th>IP Address</th><th>Action / Product</th><th>Source &amp; GPS Map</th></tr></thead>
          <tbody id="visitorsBody"></tbody>
        </table>
      </div>
    </section>

    <section class="panel" id="reviewsPanel" style="display:none;">
      <div class="panel-head">
        <div>
          <h2>Customer Reviews &amp; Showroom Visit Code</h2>
          <p class="sub" style="margin:2px 0 0;">Verified Online Delivery ratings + Walk-in Belsand Showroom visitor ratings</p>
        </div>
        <button class="btn btn-outline" id="exportReviewsBtn" type="button">Export Reviews Excel (.xlsx)</button>
      </div>
      <div class="cms-card" style="margin-bottom:14px;">
        <div class="cms-card-head">
          <h3><span class="cms-step-badge">★</span> Belsand Showroom Walk-in Review Code &amp; Link</h3>
        </div>
        <p class="sub" style="margin:0 0 10px;">Online customers can only rate after order status becomes <strong>Delivered / Sold</strong>. Customers visiting your Belsand showroom can rate any product using this Shop Visit Code or direct counter link.</p>
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;">
          <input id="shopReviewCodeIn" type="text" minlength="4" maxlength="20" value="SSB843" placeholder="e.g. SSB843" style="width:160px;font-weight:800;letter-spacing:1px;" />
          <button type="button" class="btn btn-green" id="saveShopReviewCodeBtn">Save Shop Code</button>
          <button type="button" class="btn" id="copyShopReviewLinkBtn">Copy Counter Review Link</button>
          <button type="button" class="btn btn-outline" id="shareShopReviewWaBtn">Send Link on WhatsApp</button>
        </div>
        <p id="shopReviewCodeMsg" class="sub" style="margin:8px 0 0;color:#4ade80;font-weight:700;"></p>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Date</th><th>Product / SKU</th><th>Rating</th><th>Reviewer</th><th>Verification</th><th>Comment</th><th>Status</th><th>Action</th></tr></thead>
          <tbody id="reviewsModBody"></tbody>
        </table>
      </div>
    </section>

    <section class="panel" id="teamPanel" style="display:none;">
      <div id="cloudTeamBox" style="margin-bottom:18px;display:none;">
        <div class="panel-head"><h2>Create Staff / Manager Cloud Account (Owner Only)</h2></div>
        <form id="createUserForm" class="form-grid">
          <input id="staffName" type="text" placeholder="Full Name" required />
          <input id="staffEmail" type="email" placeholder="Staff / Manager Email" required />
          <input id="staffPass" type="password" minlength="6" placeholder="Password (min 6 chars)" required />
          <select id="staffRole"><option value="staff">Staff</option><option value="manager">Manager</option><option value="owner">Owner</option></select>
          <button class="btn btn-green" type="submit">+ Create Cloud User</button>
        </form>
        <p id="teamMsg" class="sub" style="margin-top:8px;"></p>
        <div id="rolesList" style="margin-top:10px;"></div>
      </div>

      <div class="panel-head"><h2>Local Offline 6-Digit Role PINs</h2></div>
      <form id="pinsForm" class="form-grid">
        <div><label class="sub" style="display:block;margin-bottom:4px;">Owner PIN</label><input id="pinOwner" type="text" pattern="[0-9]{{6}}" maxlength="6" required /></div>
        <div><label class="sub" style="display:block;margin-bottom:4px;">Manager PIN</label><input id="pinManager" type="text" pattern="[0-9]{{6}}" maxlength="6" required /></div>
        <div><label class="sub" style="display:block;margin-bottom:4px;">Staff PIN</label><input id="pinStaff" type="text" pattern="[0-9]{{6}}" maxlength="6" required /></div>
        <div style="display:flex;align-items:end;"><button class="btn btn-outline" type="submit">Save Local PINs</button></div>
      </form>
      <p id="pinSaveMsg" class="sub" style="margin-top:8px;color:#16a34a;font-weight:700;"></p>

      <div class="cms-card" style="margin-top:16px;">
        <div class="cms-card-head">
          <h3><span class="cms-step-badge">✓</span> System Health &amp; SDLC Self-Test</h3>
          <button type="button" class="btn" id="runSdlcDiagBtn" onclick="runSdlcDiagnostics()">Run Live Diagnostics</button>
        </div>
        <p class="sub" style="margin:0 0 10px;">1-click check for Catalog sync, JSON/CMS config, Firebase auth, Service Worker PWA &amp; unique PIN security.</p>
        <div id="sdlcDiagResults" class="sub">Click &quot;Run Live Diagnostics&quot; anytime to verify all core systems.</div>
      </div>
    </section>

    <section class="panel" id="cmsProfilePanel" style="display:none;">
      <div class="panel-head">
        <div>
          <h2>Shop Profile, Contact &amp; Billing Customizer</h2>
          <p class="sub" style="margin:2px 0 0;">Edit your live Storefront header, shop address, WhatsApp number, GSTIN, UPI ID &amp; copyright — Owner Only</p>
        </div>
        <a class="btn btn-outline" href="../" target="_blank" rel="noopener">Preview Storefront ↗</a>
      </div>
      <div id="cmsStatusBannerProfile" class="status-banner"></div>
      <div class="cms-section-list">
        <div class="cms-card">
          <div class="cms-card-head"><h3><span class="cms-step-badge">1</span> Store Identity &amp; Hero Section</h3></div>
          <div class="cms-grid">
            <div class="field-grp"><label for="cfgBusinessName">Business / Store Name</label><input id="cfgBusinessName" type="text" maxlength="150" placeholder="SS Enterprises Belsand" /></div>
            <div class="field-grp"><label for="cfgHours">Opening Hours</label><input id="cfgHours" type="text" maxlength="150" placeholder="8:00 AM - 8:00 PM (Daily)" /></div>
            <div class="field-grp full"><label for="cfgHeroSubtext">Service Areas / Hero Subline</label><input id="cfgHeroSubtext" type="text" maxlength="500" placeholder="Belsand, Sitamarhi, Parsauni, Riga, Runnisaidpur, Bajpatti" /></div>
            <div class="field-grp full"><label for="cfgAddress">Full Shop Address</label><input id="cfgAddress" type="text" maxlength="300" /></div>
            <div class="field-grp"><label for="cfgLandmark">Shop Landmark</label><input id="cfgLandmark" type="text" maxlength="200" /></div>
            <div class="field-grp"><label for="cfgEmail">Support Email</label><input id="cfgEmail" type="email" maxlength="150" /></div>
          </div>
        </div>
        <div class="cms-card">
          <div class="cms-card-head"><h3><span class="cms-step-badge">2</span> Contact, Prepaid UPI &amp; GSTIN</h3></div>
          <div class="cms-grid">
            <div class="field-grp"><label for="cfgWhatsapp">WhatsApp &amp; Call Number</label><input id="cfgWhatsapp" type="text" maxlength="30" placeholder="+919931084367" /></div>
            <div class="field-grp"><label for="cfgGstin">Official GSTIN</label><input id="cfgGstin" type="text" maxlength="30" placeholder="10CRYPK8054K1Z8" /></div>
            <div class="field-grp"><label for="cfgUpiId">Prepaid UPI ID</label><input id="cfgUpiId" type="text" maxlength="100" placeholder="9931084367@ybl" /></div>
            <div class="field-grp">
              <label for="cfgUpiQrUrl">UPI QR Image URL or Upload New QR</label>
              <div style="display:flex;gap:6px;flex-wrap:wrap;">
                <input id="cfgUpiQrUrl" type="text" style="flex:1;min-width:140px;" placeholder="images/upi_qr.png" />
                <label class="btn btn-outline" style="cursor:pointer;">Upload QR<input id="cfgUpiQrFile" type="file" accept="image/*" style="display:none;" /></label>
              </div>
            </div>
          </div>
        </div>
        <div class="cms-card">
          <div class="cms-card-head"><h3><span class="cms-step-badge">3</span> Footer Legal &amp; Copyright Line</h3></div>
          <div class="cms-grid">
            <div class="field-grp full"><label for="cfgCopyrightText">Website Copyright Text</label><input id="cfgCopyrightText" type="text" maxlength="300" /></div>
          </div>
        </div>
      </div>
      <div class="cms-sticky-bar">
        <button type="button" class="btn btn-outline" onclick="resetStorefrontConfig()">Reset to Shop Defaults</button>
        <button type="button" class="btn btn-green" onclick="saveStorefrontConfig('cmsStatusBannerProfile')">Save &amp; Publish Profile Live</button>
      </div>
    </section>

    <section class="panel" id="cmsVisualsPanel" style="display:none;">
      <div class="panel-head">
        <div>
          <h2>Banners, Delivery Zone, Trust Cards &amp; Links</h2>
          <p class="sub" style="margin:2px 0 0;">Customize top bar announcements, dual promo banners, trust pillars, 20 km PIN codes &amp; Google Shop links</p>
        </div>
        <a class="btn btn-outline" href="../" target="_blank" rel="noopener">Preview Storefront ↗</a>
      </div>
      <div id="cmsStatusBannerVisuals" class="status-banner"></div>
      <div class="cms-section-list">
        <div class="cms-card">
          <div class="cms-card-head"><h3><span class="cms-step-badge">1</span> Top Bar, AI Advisor Promo &amp; 20 km Delivery PINs</h3></div>
          <div class="cms-grid">
            <div class="field-grp full"><label for="cfgTopBarText">Top Announcement Bar Text</label><input id="cfgTopBarText" type="text" maxlength="300" /></div>
            <div class="field-grp full"><label for="cfgPromoText">AI Tech Advisor Subtitle / Promo</label><input id="cfgPromoText" type="text" maxlength="600" /></div>
            <div class="field-grp full"><label for="cfgCoveredPins">Covered 6-Digit Delivery PINs (Comma-Separated)</label><input id="cfgCoveredPins" type="text" maxlength="500" placeholder="843301, 843316, 843325, 843327, 843328, 843329" /></div>
          </div>
        </div>
        <div class="cms-card">
          <div class="cms-card-head"><h3><span class="cms-step-badge">2</span> Dual Storefront Promo Banners</h3></div>
          <div class="cms-grid">
            <div class="field-grp">
              <label for="cfgBanner1Url">Banner 1 Image URL or Upload</label>
              <div style="display:flex;gap:6px;flex-wrap:wrap;">
                <input id="cfgBanner1Url" type="text" style="flex:1;min-width:140px;" />
                <label class="btn btn-outline" style="cursor:pointer;">Upload<input id="cfgBanner1File" type="file" accept="image/*" style="display:none;" /></label>
              </div>
              <div class="banner-preview-row"><img id="pvBanner1Img" class="banner-preview-thumb" src="../images/banner_ss_enterprises.jpg" alt="Banner 1 preview" /></div>
            </div>
            <div class="field-grp">
              <label for="cfgBanner2Url">Banner 2 Image URL or Upload</label>
              <div style="display:flex;gap:6px;flex-wrap:wrap;">
                <input id="cfgBanner2Url" type="text" style="flex:1;min-width:140px;" />
                <label class="btn btn-outline" style="cursor:pointer;">Upload<input id="cfgBanner2File" type="file" accept="image/*" style="display:none;" /></label>
              </div>
              <div class="banner-preview-row"><img id="pvBanner2Img" class="banner-preview-thumb" src="../images/banner_dinesh_shop.jpg" alt="Banner 2 preview" /></div>
            </div>
          </div>
        </div>
        <div class="cms-card">
          <div class="cms-card-head"><h3><span class="cms-step-badge">3</span> 4 Trust Strip Cards</h3></div>
          <div class="cms-grid">
            <div class="field-grp"><label for="cfgTrust1T">Trust Card 1 Title</label><input id="cfgTrust1T" type="text" maxlength="80" /></div>
            <div class="field-grp"><label for="cfgTrust1S">Trust Card 1 Subtitle</label><input id="cfgTrust1S" type="text" maxlength="160" /></div>
            <div class="field-grp"><label for="cfgTrust2T">Trust Card 2 Title</label><input id="cfgTrust2T" type="text" maxlength="80" /></div>
            <div class="field-grp"><label for="cfgTrust2S">Trust Card 2 Subtitle</label><input id="cfgTrust2S" type="text" maxlength="160" /></div>
            <div class="field-grp"><label for="cfgTrust3T">Trust Card 3 Title</label><input id="cfgTrust3T" type="text" maxlength="80" /></div>
            <div class="field-grp"><label for="cfgTrust3S">Trust Card 3 Subtitle</label><input id="cfgTrust3S" type="text" maxlength="160" /></div>
            <div class="field-grp"><label for="cfgTrust4T">Trust Card 4 Title</label><input id="cfgTrust4T" type="text" maxlength="80" /></div>
            <div class="field-grp"><label for="cfgTrust4S">Trust Card 4 Subtitle</label><input id="cfgTrust4S" type="text" maxlength="160" /></div>
          </div>
        </div>
        <div class="cms-card">
          <div class="cms-card-head"><h3><span class="cms-step-badge">4</span> Google Shop, Maps &amp; Social Links</h3></div>
          <div class="cms-grid">
            <div class="field-grp"><label for="cfgGoogleShopUrl">Google Shop / Business Profile URL</label><input id="cfgGoogleShopUrl" type="url" maxlength="500" /></div>
            <div class="field-grp"><label for="cfgMapsUrl">Google Maps Directions URL</label><input id="cfgMapsUrl" type="url" maxlength="500" /></div>
            <div class="field-grp"><label for="cfgJustdialUrl">Justdial Store URL</label><input id="cfgJustdialUrl" type="url" maxlength="500" /></div>
            <div class="field-grp"><label for="cfgFacebookUrl">Facebook Page URL</label><input id="cfgFacebookUrl" type="url" maxlength="500" placeholder="https://facebook.com/..." /></div>
            <div class="field-grp"><label for="cfgInstagramUrl">Instagram Profile URL</label><input id="cfgInstagramUrl" type="url" maxlength="500" placeholder="https://instagram.com/..." /></div>
          </div>
        </div>
      </div>
      <div class="cms-sticky-bar">
        <button type="button" class="btn btn-outline" onclick="resetStorefrontConfig()">Reset Defaults</button>
        <button type="button" class="btn btn-green" onclick="saveStorefrontConfig('cmsStatusBannerVisuals')">Save &amp; Publish Banners &amp; Links</button>
      </div>
    </section>

    <section class="panel" id="cmsSectionsPanel" style="display:none;">
      <div class="panel-head">
        <div>
          <h2>Website Sections Layout (Show / Hide Live)</h2>
          <p class="sub" style="margin:2px 0 0;">Turn individual Storefront blocks On or Off anytime — changes reflect live without coding</p>
        </div>
        <a class="btn btn-outline" href="../" target="_blank" rel="noopener">Preview Storefront ↗</a>
      </div>
      <div id="cmsStatusBannerSections" class="status-banner"></div>
      <div class="toggle-grid">
        <label class="toggle-card"><div><strong>Top Announcement Strip</strong><div class="sub">20 km Belsand &amp; Prepaid badge</div></div><input id="visTopBar" type="checkbox" checked /></label>
        <label class="toggle-card"><div><strong>Dual Promo Banners</strong><div class="sub">SS Enterprises &amp; DishTV counter</div></div><input id="visBanners" type="checkbox" checked /></label>
        <label class="toggle-card"><div><strong>SS Smart Tech AI Advisor</strong><div class="sub">Hinglish AI recommender &amp; FAB</div></div><input id="visAiAdvisor" type="checkbox" checked /></label>
        <label class="toggle-card"><div><strong>4-Pillar Trust Strip</strong><div class="sub">Warranty, GST, 48h, Secure UPI</div></div><input id="visTrustStrip" type="checkbox" checked /></label>
        <label class="toggle-card"><div><strong>Showroom Advisory Desk</strong><div class="sub">3 AI specialist showcase cards</div></div><input id="visShowroomDesk" type="checkbox" checked /></label>
        <label class="toggle-card"><div><strong>Inside Shop (8 Real Photos)</strong><div class="sub">Real interior shop gallery</div></div><input id="visShopPhotos" type="checkbox" checked /></label>
        <label class="toggle-card"><div><strong>Brands &amp; Store Info Grid</strong><div class="sub">Address, Hours, UPI &amp; Maps links</div></div><input id="visStoreInfo" type="checkbox" checked /></label>
        <label class="toggle-card"><div><strong>Website Footer &amp; Legal</strong><div class="sub">Categories, policies &amp; copyright</div></div><input id="visSiteFooter" type="checkbox" checked /></label>
      </div>
      <div class="cms-sticky-bar">
        <button type="button" class="btn btn-outline" onclick="resetStorefrontConfig()">Reset All On</button>
        <button type="button" class="btn btn-green" onclick="saveStorefrontConfig('cmsStatusBannerSections')">Publish Section Layout Live</button>
      </div>
    </section>

    <button type="button" id="opsSearchFab" class="ops-search-fab" aria-label="Search Product by SKU or Name">🔍 Search SKU</button>
    </main>
  </div>

  <div class="qs-modal-bg" id="quickSearchModal">
    <div class="qs-modal">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
        <div>
          <h2 style="margin:0;font-size:1.05rem;">Quick Product &amp; SKU Lookup</h2>
          <p class="sub" style="margin:2px 0 0;">Type SKU number (e.g. <code>SS-SEC-001</code> / <code>001</code>) or product name</p>
        </div>
        <button type="button" class="btn btn-outline" id="closeQuickSearchBtn">Close</button>
      </div>
      <form id="modalSearchForm" style="display:flex;gap:8px;">
        <input id="modalSearchInput" type="search" style="flex:1;min-width:0;" placeholder="SKU, Name, or Price (e.g. 2000, under 5000)..." autocomplete="off" />
        <button type="submit" class="btn btn-green">Search</button>
      </form>
      <div class="qs-chips" id="qsPriceChips">
        <button type="button" class="qs-chip active" data-pmode="all" onclick="setQsPriceMode('all', this)">All Prices</button>
        <button type="button" class="qs-chip" data-pmode="u2k" onclick="setQsPriceMode('u2k', this)">Under Rs. 2,000</button>
        <button type="button" class="qs-chip" data-pmode="2k5k" onclick="setQsPriceMode('2k5k', this)">Rs. 2k - 5k</button>
        <button type="button" class="qs-chip" data-pmode="5k15k" onclick="setQsPriceMode('5k15k', this)">Rs. 5k - 15k</button>
        <button type="button" class="qs-chip" data-pmode="15kplus" onclick="setQsPriceMode('15kplus', this)">Rs. 15,000+</button>
        <button type="button" class="qs-chip" data-pmode="blank" onclick="setQsPriceMode('blank', this)">Blank Rate</button>
      </div>
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
        <div id="quickSearchMeta" class="sub" style="flex:1;min-width:160px;"></div>
        <select id="qsSortSelect" style="padding:5px 8px;font-size:0.78rem;">
          <option value="best">Sort: Best / Closest Price</option>
          <option value="price_asc">Price: Low to High</option>
          <option value="price_desc">Price: High to Low</option>
          <option value="stock_desc">Stock: High to Low</option>
        </select>
      </div>
      <div id="quickSearchResults" style="display:flex;flex-direction:column;gap:10px;"></div>
    </div>
  </div>

  <script type="module">
    import {{ initializeApp }} from "https://www.gstatic.com/firebasejs/11.6.0/firebase-app.js";
    import {{
      getAuth, signInWithPopup, signInWithRedirect, getRedirectResult, GoogleAuthProvider,
      signInWithEmailAndPassword, createUserWithEmailAndPassword,
      onAuthStateChanged, signOut
    }} from "https://www.gstatic.com/firebasejs/11.6.0/firebase-auth.js";
    import {{
      getFirestore, initializeFirestore, persistentLocalCache, persistentMultipleTabManager,
      collection, doc, getDoc, setDoc, addDoc, updateDoc, deleteDoc,
      onSnapshot, serverTimestamp, writeBatch
    }} from "https://www.gstatic.com/firebasejs/11.6.0/firebase-firestore.js";

    if ("serviceWorker" in navigator) {{
      navigator.serviceWorker.register("./sw.js").catch(() => {{}});
    }}

    const FIREBASE_CONFIG = {{
      apiKey: "AIzaSyDSKMVyXhVmJGpDuvwj8F67RmmEWqiZF2M",
      authDomain: "ss-enterprises-belsand.firebaseapp.com",
      projectId: "ss-enterprises-belsand",
      storageBucket: "ss-enterprises-belsand.firebasestorage.app",
      messagingSenderId: "243182282511",
      appId: "1:243182282511:web:1faa3113bc3e7f6d6f407a"
    }};

    const STORAGE_KEY = "ss_enterprises_ops_app_v2";
    const STOREFRONT_CFG_KEY = "ss_enterprises_storefront_config_v1";
    const BUFFER_MAX = {buffer_max};
    const DEFAULT_ITEMS = {items_json};
    const DEFAULT_PINS = {pins_json};
    const DEFAULT_STOREFRONT_CFG = {default_cfg_json};
    const BOOTSTRAP_OWNER_EMAIL = "deepaksoni.ds701@gmail.com";

    const fbApp = initializeApp(FIREBASE_CONFIG);
    const auth = getAuth(fbApp);
    let db;
    try {{
      db = initializeFirestore(fbApp, {{
        localCache: persistentLocalCache({{ tabManager: persistentMultipleTabManager() }})
      }});
    }} catch (e) {{
      db = getFirestore(fbApp);
    }}

    function refreshSyncBadge() {{
      const pill = document.getElementById("syncModePill");
      if (!pill) return;
      if (mode === "cloud") {{
        if (navigator.onLine) {{
          pill.textContent = "CLOUD LIVE";
          pill.style.background = "rgba(34,197,94,0.16)";
          pill.style.color = "#4ade80";
        }} else {{
          pill.textContent = "OFFLINE QUEUED";
          pill.style.background = "rgba(245,158,11,0.2)";
          pill.style.color = "#fbbf24";
        }}
      }} else {{
        pill.textContent = "LOCAL DEMO";
        pill.style.background = "rgba(56,189,248,0.16)";
        pill.style.color = "#38bdf8";
      }}
    }}
    window.addEventListener("online", refreshSyncBadge);
    window.addEventListener("offline", refreshSyncBadge);

    let mode = "local"; // "cloud" | "local"
    let currentUser = null;
    let activeRole = null;
    let activeTab = "orders";
    let unsubs = [];
    let cloudRoles = [];
    let cloudVisitors = [];
    let cloudReviews = [];
    let shopReviewCode = "SSB843";
    let cloudPrivateCosts = {{}};
    let draftBillLines = [];
    let storefrontConfig = loadLocalStorefrontConfig();
    let state = loadLocalState();

    function loadLocalStorefrontConfig() {{
      try {{
        const raw = localStorage.getItem(STOREFRONT_CFG_KEY);
        if (raw) {{
          const parsed = JSON.parse(raw);
          return {{
            ...DEFAULT_STOREFRONT_CFG,
            ...parsed,
            banners: {{ ...DEFAULT_STOREFRONT_CFG.banners, ...(parsed.banners || {{}}) }},
            trustCards: {{ ...DEFAULT_STOREFRONT_CFG.trustCards, ...(parsed.trustCards || {{}}) }},
            sectionVisibility: {{ ...DEFAULT_STOREFRONT_CFG.sectionVisibility, ...(parsed.sectionVisibility || {{}}) }}
          }};
        }}
      }} catch (e) {{}}
      return JSON.parse(JSON.stringify(DEFAULT_STOREFRONT_CFG));
    }}

    function loadLocalState() {{
      try {{
        const raw = localStorage.getItem(STORAGE_KEY);
        if (raw) {{
          const parsed = JSON.parse(raw);
          if (parsed && Array.isArray(parsed.items)) {{
            const delList = Array.isArray(parsed.deletedSkus) ? parsed.deletedSkus : [];
            const delSet = new Set(delList);
            return {{
              items: parsed.items.filter(x => !x.deleted && !delSet.has(x["Master SKU"])),
              deletedSkus: delList,
              orders: Array.isArray(parsed.orders) ? parsed.orders : [],
              bills: Array.isArray(parsed.bills) ? parsed.bills : [],
              pins: parsed.pins || {{ ...DEFAULT_PINS }}
            }};
          }}
        }}
      }} catch (e) {{}}
      return {{
        items: DEFAULT_ITEMS.map(x => ({{ ...x }})),
        deletedSkus: [],
        orders: [],
        bills: [],
        pins: {{ ...DEFAULT_PINS }}
      }};
    }}

    function saveLocalState() {{
      try {{ localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); }} catch (e) {{}}
      render();
    }}

    function stopListeners() {{
      unsubs.forEach(u => {{ try {{ u(); }} catch (e) {{}} }});
      unsubs = [];
    }}

    function setErr(msg) {{
      document.getElementById("loginErr").textContent = msg || "";
    }}

    getRedirectResult(auth).catch(() => {{}});

    // Cloud Authentication handlers
    document.getElementById("googleSignInBtn").addEventListener("click", async () => {{
      setErr("");
      const provider = new GoogleAuthProvider();
      try {{
        await signInWithPopup(auth, provider);
      }} catch (err) {{
        if (err.code === "auth/popup-blocked") {{
          await signInWithRedirect(auth, provider);
        }} else if (err.code === "auth/unauthorized-domain") {{
          setErr("Add '" + location.hostname + "' in Firebase Console -> Authentication -> Settings -> Authorized domains, or use Email Sign-In.");
        }} else {{
          setErr(err.message);
        }}
      }}
    }});

    document.getElementById("emailLoginForm").addEventListener("submit", async (e) => {{
      e.preventDefault();
      setErr("");
      try {{
        await signInWithEmailAndPassword(
          auth,
          document.getElementById("emailIn").value.trim(),
          document.getElementById("passIn").value
        );
      }} catch (err) {{
        setErr(err.message);
      }}
    }});

    onAuthStateChanged(auth, async (user) => {{
      if (!user) {{
        if (mode === "cloud") {{
          stopListeners();
          activeRole = null;
          currentUser = null;
          document.getElementById("appView").style.display = "none";
          document.getElementById("loginView").style.display = "block";
        }}
        return;
      }}
      currentUser = user;
      try {{
        const roleRef = doc(db, "roles", user.uid);
        let roleSnap = await getDoc(roleRef);
        if (!roleSnap.exists() && user.email === BOOTSTRAP_OWNER_EMAIL && user.emailVerified) {{
          await setDoc(roleRef, {{
            role: "owner",
            email: user.email,
            name: (user.displayName || "Owner").slice(0, 100)
          }});
          roleSnap = await getDoc(roleRef);
        }}
        if (!roleSnap.exists()) {{
          setErr("No role assigned for " + (user.email || user.uid) + ". Ask the Owner to add your account.");
          await signOut(auth);
          return;
        }}
        mode = "cloud";
        activeRole = roleSnap.data().role;
        startCloudSync();
      }} catch (err) {{
        setErr(err.message);
      }}
    }});

    function getLocalCustomItems() {{
      try {{
        const raw = localStorage.getItem(STORAGE_KEY);
        if (!raw) return [];
        const parsed = JSON.parse(raw);
        if (!parsed || !Array.isArray(parsed.items)) return [];
        const defaultSkus = new Set(DEFAULT_ITEMS.map(d => d["Master SKU"]));
        return parsed.items.filter(it =>
          !defaultSkus.has(it["Master SKU"]) ||
          String(it["Image"] || "").startsWith("data:image/")
        );
      }} catch (e) {{
        return [];
      }}
    }}

    async function seedCloudInventoryIfNeeded(force = false) {{
      if (activeRole !== "owner") return;
      const localMap = Object.fromEntries(getLocalCustomItems().map(x => [x["Master SKU"], x]));
      const combined = [...DEFAULT_ITEMS];
      Object.values(localMap).forEach(loc => {{
        if (!combined.some(c => c["Master SKU"] === loc["Master SKU"])) combined.push(loc);
      }});
      const batch = writeBatch(db);
      for (const baseRow of combined) {{
        const sku = baseRow["Master SKU"];
        const loc = localMap[sku];
        const row = loc ? {{ ...baseRow, ...loc }} : baseRow;
        batch.set(doc(db, "inventory", sku), {{
          sku,
          name: row["Item Name"],
          brand: row["Brand"],
          category: row["Category"],
          mrp: Number(row["MRP"] || 0),
          discountPct: Number(row["Discount %"] || 0),
          sellingPrice: Number(row["Selling Price"] || 0),
          stockQty: parseInt(row["Stock Qty"] || "0", 10),
          bufferQty: parseInt(row["Buffer Qty"] || "2", 10),
          hsnCode: String(row["HSN Code"] || "0000"),
          gstPct: Number(row["GST %"] || 0),
          dataMode: row["Data Mode"] === "LIVE" || row["Data Mode"] === "ACTUAL" ? row["Data Mode"] : "DEMO",
          imageUrl: String(row["Image"] || ""),
          updatedAt: serverTimestamp()
        }}, {{ merge: !force }});
        batch.set(doc(db, "inventory_private", sku), {{
          sku,
          costPrice: Number(row["Cost Price"] || 0),
          updatedAt: serverTimestamp()
        }}, {{ merge: !force }});
      }}
      await batch.commit();
    }}

    function startCloudSync() {{
      stopListeners();
      setErr("");
      document.getElementById("loginView").style.display = "none";
      document.getElementById("appView").style.display = "flex";
      activeTab = "orders";

      let seededOnce = false;
      unsubs.push(onSnapshot(collection(db, "inventory"), async (snap) => {{
        if (snap.empty && activeRole === "owner" && !seededOnce) {{
          seededOnce = true;
          await seedCloudInventoryIfNeeded(false);
          return;
        }}
        state.items = snap.docs
          .map(d => d.data())
          .filter(v => v && v.deleted !== true)
          .map(v => ({{
            "Master SKU": v.sku,
            "Item Name": v.name,
            "Brand": v.brand,
            "Category": v.category,
            "Customer Description": v.description || "",
            "MRP": v.mrp,
            "Discount %": v.discountPct,
            "Selling Price": v.sellingPrice,
            "Stock Qty": v.stockQty,
            "Buffer Qty": v.bufferQty,
            "HSN Code": v.hsnCode,
            "GST %": v.gstPct,
            "Data Mode": v.dataMode,
            "Image": v.imageUrl || "",
            "Cost Price": cloudPrivateCosts[v.sku] ?? 0
          }}))
          .sort((a, b) => a["Master SKU"].localeCompare(b["Master SKU"]));
        render();
      }}));

      unsubs.push(onSnapshot(doc(db, "settings", "storefront_config"), (snap) => {{
        if (snap.exists()) {{
          const data = snap.data();
          storefrontConfig = {{
            ...DEFAULT_STOREFRONT_CFG,
            ...data,
            banners: {{ ...DEFAULT_STOREFRONT_CFG.banners, ...(data.banners || {{}}) }},
            trustCards: {{ ...DEFAULT_STOREFRONT_CFG.trustCards, ...(data.trustCards || {{}}) }},
            sectionVisibility: {{ ...DEFAULT_STOREFRONT_CFG.sectionVisibility, ...(data.sectionVisibility || {{}}) }}
          }};
          try {{ localStorage.setItem(STOREFRONT_CFG_KEY, JSON.stringify(storefrontConfig)); }} catch (e) {{}}
          if (activeRole === "owner") populateStorefrontCmsForms();
        }}
      }}, () => {{}}));

      unsubs.push(onSnapshot(collection(db, "orders"), (snap) => {{
        state.orders = snap.docs.map(d => ({{ id: d.id, ...d.data() }}))
          .sort((a, b) => String(b.date).localeCompare(String(a.date)));
        render();
      }}));

      if (activeRole === "owner" || activeRole === "manager") {{
        unsubs.push(onSnapshot(collection(db, "invoices"), (snap) => {{
          state.bills = snap.docs.map(d => ({{ id: d.id, ...d.data() }}))
            .sort((a, b) => String(b.billNo).localeCompare(String(a.billNo)));
          renderBillBook();
        }}));
        unsubs.push(onSnapshot(collection(db, "visitor_logs"), (snap) => {{
          cloudVisitors = snap.docs.map(d => ({{ id: d.id, ...d.data() }}))
            .sort((a, b) => ((b.createdAt && b.createdAt.seconds) || 0) - ((a.createdAt && a.createdAt.seconds) || 0));
          renderVisitors();
        }}));
        unsubs.push(onSnapshot(doc(db, "settings", "review_gate"), (snap) => {{
          if (snap.exists() && snap.data().shopReviewCode) {{
            shopReviewCode = String(snap.data().shopReviewCode).trim();
            const inp = document.getElementById("shopReviewCodeIn");
            if (inp) inp.value = shopReviewCode;
          }}
        }}, () => {{}}));
        unsubs.push(onSnapshot(collection(db, "product_reviews"), (snap) => {{
          cloudReviews = snap.docs.map(d => ({{ id: d.id, ...d.data() }}))
            .sort((a, b) => ((b.createdAt && b.createdAt.seconds) || 0) - ((a.createdAt && a.createdAt.seconds) || 0));
          renderReviewsPanel();
        }}, () => {{}}));
      }}

      if (activeRole === "owner") {{
        unsubs.push(onSnapshot(collection(db, "inventory_private"), (snap) => {{
          cloudPrivateCosts = {{}};
          snap.docs.forEach(d => {{ cloudPrivateCosts[d.id] = Number(d.data().costPrice || 0); }});
          state.items.forEach(i => {{ i["Cost Price"] = cloudPrivateCosts[i["Master SKU"]] ?? 0; }});
          render();
        }}));
        unsubs.push(onSnapshot(collection(db, "roles"), (snap) => {{
          cloudRoles = snap.docs.map(d => ({{ uid: d.id, ...d.data() }}));
          renderTeamRoles();
        }}));
      }}
      render();
    }}

    // Offline / Local Demo PIN Login
    document.getElementById("pinLoginForm").addEventListener("submit", (e) => {{
      e.preventDefault();
      const entered = document.getElementById("pinInput").value.trim();
      const matched = Object.entries(state.pins).find(([, pin]) => pin === entered);
      if (!matched) {{
        setErr("Invalid 6-digit Demo PIN.");
        return;
      }}
      mode = "local";
      activeRole = matched[0];
      document.getElementById("pinInput").value = "";
      setErr("");
      document.getElementById("loginView").style.display = "none";
      document.getElementById("appView").style.display = "flex";
      activeTab = "orders";
      render();
    }});

    document.getElementById("logoutBtn").addEventListener("click", async () => {{
      stopListeners();
      activeRole = null;
      if (mode === "cloud" && auth.currentUser) {{
        await signOut(auth);
      }}
      mode = "local";
      document.getElementById("appView").style.display = "none";
      document.getElementById("loginView").style.display = "block";
    }});

    document.getElementById("seedCloudBtn").addEventListener("click", async () => {{
      await seedCloudInventoryIfNeeded(true);
      alert("Synced 35 products to Cloud Firestore!");
    }});

    document.getElementById("syncLocalEditsBtn").addEventListener("click", async () => {{
      if (mode !== "cloud" || activeRole !== "owner") return;
      const custom = getLocalCustomItems();
      if (!custom.length) {{
        alert("No offline photos or custom items found on this device.");
        return;
      }}
      const batch = writeBatch(db);
      for (const row of custom) {{
        const sku = row["Master SKU"];
        batch.set(doc(db, "inventory", sku), {{
          sku,
          name: row["Item Name"],
          brand: row["Brand"] || "",
          category: row["Category"] || "Security & Surveillance",
          mrp: Number(row["MRP"] || 0),
          discountPct: Number(row["Discount %"] || 0),
          sellingPrice: Number(row["Selling Price"] || 0),
          stockQty: parseInt(row["Stock Qty"] || "0", 10),
          bufferQty: parseInt(row["Buffer Qty"] || String(BUFFER_MAX), 10),
          hsnCode: String(row["HSN Code"] || "0000"),
          gstPct: Number(row["GST %"] || 18),
          dataMode: row["Data Mode"] === "LIVE" || row["Data Mode"] === "ACTUAL" ? row["Data Mode"] : "LIVE",
          imageUrl: String(row["Image"] || ""),
          description: String(row["Customer Description"] || ""),
          deleted: false,
          updatedAt: serverTimestamp()
        }}, {{ merge: true }});
        if (row["Cost Price"] !== undefined) {{
          batch.set(doc(db, "inventory_private", sku), {{
            sku,
            costPrice: Number(row["Cost Price"] || 0),
            updatedAt: serverTimestamp()
          }}, {{ merge: true }});
        }}
      }}
      await batch.commit();
      showInvStatus(`Successful! Pushed ${{custom.length}} local item/photo update(s) to Live Website & Cloud!`, "ok");
      render();
    }});

    function populateOrderDropdown() {{
      document.getElementById("ordSku").innerHTML = state.items.map(i =>
        `<option value="${{i["Master SKU"]}}">${{i["Item Name"]}} (Rs. ${{i["Selling Price"] || 0}})</option>`
      ).join("");
    }}

    function getOrderCollectionSplit(o) {{
      const amt = Number(o.amount || 0);
      if (typeof o.cashAmount === "number" || typeof o.onlineAmount === "number") {{
        return {{ cash: Number(o.cashAmount || 0), online: Number(o.onlineAmount || 0) }};
      }}
      const p = String(o.pay || "");
      if (p === "Cash") return {{ cash: amt, online: 0 }};
      return {{ cash: 0, online: amt }};
    }}

    function renderKpis() {{
      const lowCount = state.items.filter(i => Number(i["Stock Qty"] || 0) <= BUFFER_MAX).length;
      const soldOrders = state.orders.filter(o => o.status === "Delivered / Sold" || o.status === "Paid" || o.status === "Paid / Confirmed").length;
      const rejectedOrders = state.orders.filter(o => o.status === "Rejected / Cancelled").length;
      const pendingOrders = state.orders.filter(o => !["Delivered / Sold", "Paid", "Rejected / Cancelled"].includes(o.status)).length;
      const validOrders = state.orders.filter(o => o.status !== "Rejected / Cancelled");
      const totalSales = validOrders.reduce((s, o) => s + Number(o.amount || 0), 0);
      const onlineSalesCount = validOrders.filter(o => (o.saleChannel || "Online") === "Online").length;
      const offlineSalesCount = validOrders.filter(o => o.saleChannel === "Offline").length;
      const cashCollected = validOrders.reduce((s, o) => s + getOrderCollectionSplit(o).cash, 0);
      const onlineCollected = validOrders.reduce((s, o) => s + getOrderCollectionSplit(o).online, 0);
      const totalCost = validOrders.reduce((s, o) => {{
        const item = state.items.find(x => x["Master SKU"] === o.sku);
        const unitCost = item ? Number(item["Cost Price"] || 0) : Number(o.cost || 0);
        return s + unitCost * Number(o.qty || 1);
      }}, 0);

      const cards = [
        {{ label: mode === "cloud" ? "CLOUD SYNC" : "LOCAL DEMO", val: activeRole.toUpperCase() }},
        {{ label: "Online / Offline", val: `${{onlineSalesCount}} On / ${{offlineSalesCount}} Off` }},
        {{ label: "Cash Collected", val: `Rs. ${{cashCollected}}` }},
        {{ label: "Online / UPI Coll.", val: `Rs. ${{onlineCollected}}` }},
        {{ label: "Sold / Pending / Rej", val: `${{soldOrders}} / ${{pendingOrders}} / ${{rejectedOrders}}` }},
        {{ label: "Low-Stock", val: lowCount }}
      ];
      if (activeRole === "owner") {{
        cards.push({{ label: "Total Sales", val: `Rs. ${{totalSales}}` }});
        cards.push({{ label: "Est. Profit", val: `Rs. ${{totalSales - totalCost}}` }});
      }} else if (activeRole === "manager") {{
        cards.push({{ label: "Sales Total", val: `Rs. ${{totalSales}}` }});
      }}
      document.getElementById("kpiGrid").innerHTML = cards.map(c =>
        `<div class="kpi"><div class="kpi-label">${{c.label}}</div><div class="kpi-val">${{c.val}}</div></div>`
      ).join("");
    }}

    function renderOrders() {{
      const body = document.getElementById("ordersBody");
      const chFilter = (document.getElementById("ordChannelFilter")?.value || "ALL");
      const list = state.orders
        .map((o, idx) => ({{ o, idx }}))
        .filter(({{ o }}) => chFilter === "ALL" || (o.saleChannel || "Online") === chFilter);
      if (!list.length) {{
        body.innerHTML = `<tr><td colspan="8" style="color:var(--muted);">No matching sales / orders logged yet.</td></tr>`;
        return;
      }}
      body.innerHTML = list.map(({{ o, idx }}) => {{
        const ch = o.saleChannel || "Online";
        const split = getOrderCollectionSplit(o);
        const splitSub = o.pay === "Split (2-Part)"
          ? `<br><small style="color:#38bdf8;">Cash: Rs. ${{split.cash}} + Online: Rs. ${{split.online}}</small>`
          : (o.payRef ? `<br><small style="color:var(--muted);">Ref: ${{o.payRef}}</small>` : "");
        const contactSub = [o.customerPhone, o.customerEmail, o.trackingCode].filter(Boolean).join(" • ");
        return `
        <tr>
          <td>${{o.date}}</td>
          <td><span class="badge ${{ch === "Online" ? "ok" : "low"}}">${{ch}}</span></td>
          <td><strong>${{o.item}}</strong><br><small style="color:var(--muted);">${{o.sku}}</small></td>
          <td>${{o.qty}}</td>
          <td>${{o.cust}}<br><small style="color:var(--muted);">${{o.area}}${{contactSub ? " | " + contactSub : ""}}</small></td>
          <td>${{o.pay}}${{splitSub}}</td>
          <td>Rs. ${{o.amount}}</td>
          <td>
            <select onchange="updateOrderStatus(${{idx}}, this.value)">
              ${{["New Order","Paid / Confirmed","Site Survey / Installation","Installation Scheduled","Out for Delivery","Delivered / Sold","Pending","Rejected / Cancelled","Paid"].map(st =>
                `<option value="${{st}}" ${{o.status === st ? "selected" : ""}}>${{st}}</option>`
              ).join("")}}
            </select>
            ${{(activeRole === "owner" || activeRole === "manager") ? `<button type="button" class="btn btn-outline" style="padding:3px 7px;font-size:0.72rem;margin-left:4px;" onclick="billFromOrder(${{idx}})">Bill</button>` : ""}}
          </td>
        </tr>`;
      }}).join("");
    }}

    function getOpsSubCategory(item) {{
      const explicit = String(item["Sub-Category"] || item.subCategory || "").trim();
      if (explicit) return explicit;
      const cat = String(item.Category || "").toLowerCase();
      const txt = `${{item["Item Name"] || ""}} ${{item["Customer Description"] || ""}}`.toLowerCase();
      if (cat.includes("security") || cat.includes("cctv")) {{
        if (/dvr|nvr|hard disk|hdd/.test(txt)) return "DVR / NVR & Storage";
        if (/power supply|bnc|battery|package|cable|ups/.test(txt)) return "CCTV Power & Installation";
        return "CCTV Cameras";
      }}
      if (cat.includes("network") || cat.includes("internet")) {{
        if (/switch|cable|fiber|patch/.test(txt)) return "Switches & LAN/Fiber Cables";
        return "Wi-Fi, SIM Routers & Mesh";
      }}
      if (cat.includes("smart")) {{
        if (/doorbell|lock|voice|biometric/.test(txt)) return "Smart Locks & Security";
        return "Smart Plugs, Switches & Bulbs";
      }}
      if (cat.includes("furniture") || cat.includes("almirah")) {{
        if (/sofa|sectional/.test(txt)) return "Sofas & Living Room Sets";
        return "Almirahs & Showcases";
      }}
      if (cat.includes("power") || cat.includes("appliances")) {{
        if (/inverter|battery|solar|pcu/.test(txt)) return "Inverters, Batteries & Solar";
        if (/\\btv\\b|dish tv|dth|set-top/.test(txt)) return "LED TVs & Dish TV DTH";
        if (/speaker|jolt|thump|monster|dj/.test(txt)) return "DJ & Party Speakers";
        if (/refrigerator|fridge|washing|cooler|fan/.test(txt)) return "Refrigerators, Coolers & Fans";
        return "Kitchen & Home Utilities";
      }}
      return "Power Strips & Accessories";
    }}

    window.setInvCat = function(cat) {{
      const catSel = document.getElementById("invCatFilter");
      const subSel = document.getElementById("invSubCatFilter");
      if (catSel) catSel.value = cat;
      if (subSel) subSel.value = "";
      renderInventory();
      renderReviewsPanel();
    }};

    window.setInvSubCat = function(sub) {{
      const subSel = document.getElementById("invSubCatFilter");
      if (subSel) subSel.value = sub;
      renderInventory();
      renderReviewsPanel();
    }};

    function renderInventory() {{
      const q = (document.getElementById("invSearch").value || "").trim().toLowerCase();
      const catSel = document.getElementById("invCatFilter");
      const subSel = document.getElementById("invSubCatFilter");
      const activeCat = catSel ? catSel.value : "";
      const catCounts = {{}};
      state.items.forEach(i => {{
        const c = i.Category || "General";
        catCounts[c] = (catCounts[c] || 0) + 1;
      }});
      const cats = Object.keys(catCounts).sort();
      if (catSel) {{
        catSel.innerHTML = `<option value="">All Categories (${{state.items.length}})</option>` +
          cats.map(c => `<option value="${{escQs(c)}}">${{escQs(c)}} (${{catCounts[c]}})</option>`).join("");
        catSel.value = activeCat;
      }}
      const catChips = document.getElementById("invCatChips");
      if (catChips) {{
        catChips.innerHTML = [`<button type="button" class="inv-cat-pill ${{activeCat === "" ? "active" : ""}}" onclick="setInvCat('')">All (${{state.items.length}})</button>`]
          .concat(cats.map(c => `<button type="button" class="inv-cat-pill ${{activeCat === c ? "active" : ""}}" onclick="setInvCat('${{escQs(c)}}')">${{escQs(c)}} (${{catCounts[c]}})</button>`))
          .join("");
      }}

      const inCat = state.items.filter(i => !activeCat || (i.Category || "General") === activeCat);
      const subCounts = {{}};
      inCat.forEach(i => {{
        const sc = getOpsSubCategory(i);
        subCounts[sc] = (subCounts[sc] || 0) + 1;
      }});
      const subCats = Object.keys(subCounts).sort();
      let activeSub = subSel ? subSel.value : "";
      if (activeSub && !subCounts[activeSub]) activeSub = "";
      if (subSel) {{
        subSel.innerHTML = `<option value="">All Sub-Categories (${{inCat.length}})</option>` +
          subCats.map(sc => `<option value="${{escQs(sc)}}">${{escQs(sc)}} (${{subCounts[sc]}})</option>`).join("");
        subSel.value = activeSub;
      }}
      const subChips = document.getElementById("invSubCatChips");
      if (subChips) {{
        subChips.innerHTML = [`<button type="button" class="inv-sub-pill ${{activeSub === "" ? "active" : ""}}" onclick="setInvSubCat('')">All Sub-Categories (${{inCat.length}})</button>`]
          .concat(subCats.map(sc => `<button type="button" class="inv-sub-pill ${{activeSub === sc ? "active" : ""}}" onclick="setInvSubCat('${{escQs(sc)}}')">${{escQs(sc)}} (${{subCounts[sc]}})</button>`))
          .join("");
      }}

      const canEditStock = activeRole === "owner" || activeRole === "manager";
      const isOwner = activeRole === "owner";
      const colSpan = isOwner ? 12 : 9;

      document.getElementById("invHead").innerHTML = `<tr>
        <th>Photo</th><th>SKU</th><th>Product &amp; Sub-Category</th>${{isOwner ? "<th>Customer Description</th>" : ""}}<th>Brand</th><th>Stock</th>
        ${{isOwner ? "<th>Cost</th>" : ""}}
        <th>MRP</th><th>Disc %</th><th>Selling</th><th>Status</th>${{isOwner ? "<th>Delete</th>" : ""}}
      </tr>`;

      const filtered = inCat
        .map(i => ({{ ...i, _subCat: getOpsSubCategory(i) }}))
        .filter(i => {{
          if (activeSub && i._subCat !== activeSub) return false;
          if (q && !(i["Master SKU"] + " " + i["Item Name"] + " " + i.Brand + " " + i.Category + " " + i._subCat + " " + (i["Customer Description"] || "")).toLowerCase().includes(q)) return false;
          return true;
        }})
        .sort((a, b) =>
          String(a.Category || "").localeCompare(String(b.Category || "")) ||
          String(a._subCat || "").localeCompare(String(b._subCat || "")) ||
          String(a["Master SKU"] || "").localeCompare(String(b["Master SKU"] || ""))
        );

      const groupCounts = {{}};
      filtered.forEach(i => {{
        const gk = `${{i.Category || "General"}}|||${{i._subCat}}`;
        groupCounts[gk] = (groupCounts[gk] || 0) + 1;
      }});
      let lastGroup = "";

      document.getElementById("invBody").innerHTML = filtered.map(i => {{
        const gk = `${{i.Category || "General"}}|||${{i._subCat}}`;
        let groupHeaderHtml = "";
        if (gk !== lastGroup) {{
          lastGroup = gk;
          groupHeaderHtml = `<tr class="inv-group-row"><td colspan="${{colSpan}}">${{escQs(i.Category || "General")}} &rsaquo; <span style="color:var(--primary);">${{escQs(i._subCat)}}</span> <span class="badge" style="margin-left:6px;">${{groupCounts[gk]}} item(s)</span></td></tr>`;
        }}
        const qty = Number(i["Stock Qty"] || 0);
        const isLow = qty <= BUFFER_MAX;
        const sku = i["Master SKU"];
        const skuSafe = escQs(sku);
        const rawImg = i["Image"] || "";
        const imgSrc = rawImg.startsWith("data:") || rawImg.startsWith("http") || rawImg.startsWith("../")
          ? rawImg
          : (rawImg ? "../" + rawImg : "");
        const photoCell = `<td>
          ${{imgSrc ? `<img src="${{escQs(imgSrc)}}" alt="${{skuSafe}}" style="width:48px;height:36px;object-fit:cover;border-radius:6px;display:block;margin-bottom:4px;border:1px solid var(--border);" />` : ""}}
          ${{isOwner ? `<label class="btn btn-outline" style="padding:3px 7px;font-size:0.72rem;display:inline-block;cursor:pointer;">Photo<input type="file" accept="image/*" style="display:none;" onchange="uploadProductPhoto('${{skuSafe}}', this)" /></label>` : ""}}
        </td>`;
        const descCell = isOwner
          ? `<td><input class="desc-in" type="text" maxlength="600" value="${{escQs(i["Customer Description"] || "")}}" placeholder="Customer description..." onchange="editDesc('${{skuSafe}}',this.value)" /></td>`
          : "";
        const stockCell = canEditStock
          ? `<div style="display:inline-flex;align-items:center;gap:4px;"><button class="qty-btn" onclick="adjStock('${{skuSafe}}', -1)">-</button><strong>${{qty}}</strong><button class="qty-btn" onclick="adjStock('${{skuSafe}}', 1)">+</button></div>`
          : `<strong>${{qty}}</strong>`;
        const costCell = isOwner
          ? `<td><input class="num-in" type="number" value="${{i["Cost Price"] || 0}}" onchange="editCost('${{skuSafe}}',this.value)" /></td>`
          : "";
        const mrpCell = isOwner
          ? `<input class="num-in" type="number" value="${{i["MRP"] || 0}}" onchange="editPrice('${{skuSafe}}','MRP',this.value)" />`
          : `Rs. ${{i["MRP"] || 0}}`;
        const discCell = isOwner
          ? `<input class="num-in" type="number" value="${{i["Discount %"] || 0}}" onchange="editPrice('${{skuSafe}}','Discount %',this.value)" />`
          : `${{i["Discount %"] || 0}}%`;
        const delCell = isOwner
          ? `<td><button type="button" class="btn btn-red" style="padding:4px 9px;font-size:0.74rem;" onclick="deleteProduct('${{skuSafe}}')">Delete</button></td>`
          : "";

        return `${{groupHeaderHtml}}<tr>
          ${{photoCell}}
          <td><code>${{skuSafe}}</code></td>
          <td><strong>${{escQs(i["Item Name"])}}</strong><br><small style="color:var(--muted);">${{escQs(i.Category)}}</small><br><span class="inv-sub-badge">${{escQs(i._subCat)}}</span></td>
          ${{descCell}}
          <td>${{escQs(i.Brand)}}</td>
          <td>${{stockCell}}</td>
          ${{costCell}}
          <td>${{mrpCell}}</td>
          <td>${{discCell}}</td>
          <td><strong>${{Number(i["Selling Price"] || 0) > 0 ? "Rs. " + i["Selling Price"] : "Blank (Ask Rate)"}}</strong></td>
          <td><span class="badge ${{isLow ? "low" : "ok"}}">${{isLow ? "Low Stock" : "OK"}}</span></td>
          ${{delCell}}
        </tr>`;
      }}).join("") || `<tr><td colspan="${{colSpan}}" style="color:var(--muted);text-align:center;padding:18px;">No products match your search/filter.</td></tr>`;
    }}

    function renderAlerts() {{
      const low = state.items.filter(i => Number(i["Stock Qty"] || 0) <= BUFFER_MAX);
      const el = document.getElementById("alertsList");
      el.innerHTML = low.length
        ? low.map(i => `<div style="display:flex;justify-content:space-between;align-items:center;padding:8px 0;border-bottom:1px solid var(--border);font-size:0.88rem;"><div><strong>${{i["Item Name"]}}</strong> (${{i["Master SKU"]}})</div><span class="badge low">${{i["Stock Qty"]}} left</span></div>`).join("")
        : `<p style="color:var(--muted);font-size:0.9rem;">All items are above the reorder buffer (&gt; ${{BUFFER_MAX}} pcs).</p>`;
    }}

    function renderTeamRoles() {{
      const el = document.getElementById("rolesList");
      if (!cloudRoles.length) {{ el.innerHTML = ""; return; }}
      el.innerHTML = cloudRoles.map(r =>
        `<div style="display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid var(--border);font-size:0.82rem;"><span><strong>${{r.name}}</strong> (${{r.email}})</span><span class="badge">${{r.role.toUpperCase()}}</span></div>`
      ).join("");
    }}

    function showInvStatus(msg, kind = "ok") {{
      const el = document.getElementById("invBanner");
      if (!el) return;
      el.className = "status-banner " + kind;
      el.textContent = msg;
    }}

    function compressImageToDataUrl(file) {{
      return new Promise((resolve, reject) => {{
        const reader = new FileReader();
        reader.onerror = () => reject(new Error("Could not read image"));
        reader.onload = () => {{
          const img = new Image();
          img.onerror = () => reject(new Error("Invalid image"));
          img.onload = () => {{
            const canvas = document.createElement("canvas");
            const scale = Math.min(360 / img.width, 240 / img.height, 1);
            canvas.width = Math.max(1, Math.round(img.width * scale));
            canvas.height = Math.max(1, Math.round(img.height * scale));
            canvas.getContext("2d").drawImage(img, 0, 0, canvas.width, canvas.height);
            let out = canvas.toDataURL("image/jpeg", 0.72);
            if (out.length > 90000) out = canvas.toDataURL("image/jpeg", 0.50);
            if (out.length > 90000) out = canvas.toDataURL("image/jpeg", 0.35);
            resolve(out);
          }};
          img.src = reader.result;
        }};
        reader.readAsDataURL(file);
      }});
    }}

    window.uploadProductPhoto = async function(sku, input) {{
      const file = input.files && input.files[0];
      if (!file) return;
      showInvStatus(`Uploading photo for ${{sku}}...`, "info");
      try {{
        const dataUrl = await compressImageToDataUrl(file);
        if (dataUrl.length > 98000) {{
          throw new Error("Compressed photo still too large for Firestore (>98KB). Try a smaller image.");
        }}
        if (mode === "cloud") {{
          await updateDoc(doc(db, "inventory", sku), {{ imageUrl: dataUrl, updatedAt: serverTimestamp() }});
        }} else {{
          const item = state.items.find(x => x["Master SKU"] === sku);
          if (item) {{ item["Image"] = dataUrl; saveLocalState(); }}
        }}
        showInvStatus(`Successful! Photo updated for ${{sku}} (${{mode === "cloud" ? "Synced to Cloud & Storefront" : "Saved Locally"}}).`, "ok");
      }} catch (err) {{
        showInvStatus(`Photo upload failed for ${{sku}}: ${{err.message}}`, "err");
      }} finally {{
        input.value = "";
      }}
    }};

    document.getElementById("addProductForm").addEventListener("submit", async (e) => {{
      e.preventDefault();
      if (activeRole !== "owner") return;
      const sku = document.getElementById("newSku").value.trim().replace(/[/\\s]+/g, "-");
      const name = document.getElementById("newName").value.trim();
      const brand = document.getElementById("newBrand").value.trim();
      const category = document.getElementById("newCat").value;
      const cost = Math.max(0, Number(document.getElementById("newCost").value || 0));
      const mrp = Math.max(0, Number(document.getElementById("newMrp").value || 0));
      const disc = Math.min(100, Math.max(0, Number(document.getElementById("newDisc").value || 0)));
      const qty = Math.max(0, parseInt(document.getElementById("newQty").value || "0", 10));
      const selling = mrp > 0 ? Math.round(mrp * (1 - disc / 100)) : 0;
      const fileInput = document.getElementById("newImgFile");
      showInvStatus(`Saving product ${{sku}} (${{name}})...`, "info");
      try {{
        let imgUrl = "";
        if (fileInput.files && fileInput.files[0]) {{
          imgUrl = await compressImageToDataUrl(fileInput.files[0]);
          if (imgUrl.length > 98000) {{
            throw new Error("Photo too large after compression. Try another photo.");
          }}
        }}
        const descVal = (document.getElementById("newDesc")?.value || "").trim() || `${{brand}} ${{category}} — Authorized Dealer Warranty`;
        state.deletedSkus = (state.deletedSkus || []).filter(s => s !== sku);
        if (mode === "cloud") {{
          await setDoc(doc(db, "inventory", sku), {{
            sku, name, brand, category, description: descVal, mrp, discountPct: disc, sellingPrice: selling,
            stockQty: qty, bufferQty: BUFFER_MAX, hsnCode: "0000", gstPct: 18, dataMode: "LIVE",
            imageUrl: imgUrl, deleted: false, updatedAt: serverTimestamp()
          }});
          await setDoc(doc(db, "inventory_private", sku), {{ sku, costPrice: cost, updatedAt: serverTimestamp() }});
        }} else {{
          state.items = state.items.filter(x => x["Master SKU"] !== sku);
          state.items.unshift({{
            "Master SKU": sku, "Item Name": name, "Brand": brand, "Category": category,
            "Customer Description": descVal,
            "Cost Price": String(cost), "MRP": String(mrp), "Discount %": String(disc),
            "Selling Price": String(selling), "Stock Qty": String(qty), "Buffer Qty": String(BUFFER_MAX),
            "HSN Code": "0000", "GST %": "18", "Data Mode": "LIVE", "Image": imgUrl, deleted: false
          }});
          saveLocalState();
        }}
        e.target.reset();
        document.getElementById("invSearch").value = sku;
        renderInventory();
      renderReviewsPanel();
        showInvStatus(`Successful! Product ${{sku}} (${{name}}) added & synced (${{mode === "cloud" ? "Cloud + Storefront" : "Local Demo"}}).`, "ok");
      }} catch (err) {{
        showInvStatus(`Add product failed: ${{err.message}}`, "err");
      }}
    }});

    window.adjStock = async function(sku, delta) {{
      const item = state.items.find(x => x["Master SKU"] === sku);
      if (!item) return;
      const next = Math.max(0, Number(item["Stock Qty"] || 0) + delta);
      if (mode === "cloud") {{
        await updateDoc(doc(db, "inventory", sku), {{ stockQty: next, updatedAt: serverTimestamp() }});
      }} else {{
        item["Stock Qty"] = String(next);
        saveLocalState();
      }}
    }};

    window.editCost = async function(sku, val) {{
      const cost = Math.max(0, Number(val || 0));
      if (mode === "cloud") {{
        await setDoc(doc(db, "inventory_private", sku), {{ sku, costPrice: cost, updatedAt: serverTimestamp() }}, {{ merge: true }});
      }} else {{
        const item = state.items.find(x => x["Master SKU"] === sku);
        if (item) {{ item["Cost Price"] = String(cost); saveLocalState(); }}
      }}
    }};

    window.editPrice = async function(sku, field, val) {{
      const item = state.items.find(x => x["Master SKU"] === sku);
      if (!item) return;
      item[field] = String(Math.max(0, Number(val || 0)));
      const mrp = Number(item["MRP"] || 0);
      const disc = Number(item["Discount %"] || 0);
      const selling = mrp > 0 ? Math.round(mrp * (1 - disc / 100)) : Number(item["Selling Price"] || 0);
      if (mode === "cloud") {{
        await updateDoc(doc(db, "inventory", sku), {{ mrp, discountPct: disc, sellingPrice: selling, updatedAt: serverTimestamp() }});
      }} else {{
        item["Selling Price"] = String(selling);
        saveLocalState();
      }}
    }};

    window.updateOrderStatus = async function(idx, newStatus) {{
      const ord = state.orders[idx];
      if (!ord) return;
      if (mode === "cloud" && ord.id) {{
        await updateDoc(doc(db, "orders", ord.id), {{ status: newStatus, updatedAt: serverTimestamp() }});
      }} else {{
        ord.status = newStatus;
        saveLocalState();
      }}
    }};

    function getCurrentOrderTotal() {{
      const sku = document.getElementById("ordSku").value;
      const qty = Math.max(1, parseInt(document.getElementById("ordQty").value || "1", 10));
      const item = state.items.find(x => x["Master SKU"] === sku);
      return (item ? Number(item["Selling Price"] || 0) : 0) * qty;
    }}

    function syncOrderSplitUi() {{
      const pay = document.getElementById("ordPay").value;
      const box = document.getElementById("ordSplitBox");
      const isSplit = pay === "Split (2-Part)";
      box.style.display = isSplit ? "flex" : "none";
      if (!isSplit) return;
      const total = getCurrentOrderTotal();
      const cashEl = document.getElementById("ordCashIn");
      const onlEl = document.getElementById("ordOnlineIn");
      if (Number(cashEl.value || 0) === 0 && Number(onlEl.value || 0) === 0 && total > 0) {{
        const halfCash = Math.floor(total / 2);
        cashEl.value = halfCash;
        onlEl.value = total - halfCash;
      }}
      const sum = Number(cashEl.value || 0) + Number(onlEl.value || 0);
      document.getElementById("ordSplitHint").textContent = `Total Order: Rs. ${{total}} | Entered: Rs. ${{sum}}`;
    }}

    document.getElementById("ordPay").addEventListener("change", syncOrderSplitUi);
    document.getElementById("ordSku").addEventListener("change", syncOrderSplitUi);
    document.getElementById("ordQty").addEventListener("input", syncOrderSplitUi);
    document.getElementById("ordCashIn").addEventListener("input", () => {{
      const total = getCurrentOrderTotal();
      const c = Math.max(0, Number(document.getElementById("ordCashIn").value || 0));
      if (total >= c) document.getElementById("ordOnlineIn").value = total - c;
      syncOrderSplitUi();
    }});
    document.getElementById("ordOnlineIn").addEventListener("input", syncOrderSplitUi);
    document.getElementById("ordChannelFilter").addEventListener("change", renderOrders);

    document.getElementById("orderForm").addEventListener("submit", async (e) => {{
      e.preventDefault();
      const sku = document.getElementById("ordSku").value;
      const qty = Math.max(1, parseInt(document.getElementById("ordQty").value || "1", 10));
      const cust = document.getElementById("ordCust").value.trim();
      const customerPhone = document.getElementById("ordCustPhone").value.trim();
      const customerEmail = document.getElementById("ordCustEmail").value.trim().toLowerCase();
      const area = document.getElementById("ordArea").value.trim();
      const saleChannel = document.getElementById("ordChannel").value;
      const pay = document.getElementById("ordPay").value;
      const payRef = document.getElementById("ordRefIn").value.trim();
      const status = document.getElementById("ordStatus").value;
      const item = state.items.find(x => x["Master SKU"] === sku);
      if (!item) return;

      const sell = Number(item["Selling Price"] || 0);
      const amount = sell * qty;
      let cashAmount = 0, onlineAmount = 0;
      if (pay === "Cash") {{
        cashAmount = amount;
      }} else if (pay === "Split (2-Part)") {{
        cashAmount = Math.max(0, Number(document.getElementById("ordCashIn").value || 0));
        onlineAmount = Math.max(0, Number(document.getElementById("ordOnlineIn").value || 0));
      }} else {{
        onlineAmount = amount;
      }}
      const dateStr = new Date().toISOString().slice(0, 10);
      const trackingCode = "ORD-" + String(Date.now()).slice(-6);

      if (mode === "cloud") {{
        await addDoc(collection(db, "orders"), {{
          date: dateStr, sku, item: item["Item Name"], qty, cust, area,
          customerPhone, customerEmail, trackingCode,
          saleChannel, pay, cashAmount, onlineAmount, payRef,
          amount, status,
          createdBy: currentUser.uid,
          updatedAt: serverTimestamp()
        }});
        if (activeRole === "owner" || activeRole === "manager") {{
          const nextQty = Math.max(0, Number(item["Stock Qty"] || 0) - qty);
          await updateDoc(doc(db, "inventory", sku), {{ stockQty: nextQty, updatedAt: serverTimestamp() }});
        }}
      }} else {{
        const cost = Number(item["Cost Price"] || 0);
        item["Stock Qty"] = String(Math.max(0, Number(item["Stock Qty"] || 0) - qty));
        state.orders.unshift({{ date: dateStr, sku, item: item["Item Name"], qty, cust, area, customerPhone, customerEmail, trackingCode, saleChannel, pay, cashAmount, onlineAmount, payRef, amount, cost: cost * qty, status }});
        saveLocalState();
      }}
      e.target.reset();
      document.getElementById("ordQty").value = "1";
      document.getElementById("ordCashIn").value = "0";
      document.getElementById("ordOnlineIn").value = "0";
      syncOrderSplitUi();
    }});

    document.getElementById("createUserForm").addEventListener("submit", async (e) => {{
      e.preventDefault();
      if (mode !== "cloud" || activeRole !== "owner") return;
      const name = document.getElementById("staffName").value.trim();
      const email = document.getElementById("staffEmail").value.trim();
      const pass = document.getElementById("staffPass").value;
      const role = document.getElementById("staffRole").value;
      const msgEl = document.getElementById("teamMsg");
      try {{
        const secApp = initializeApp(FIREBASE_CONFIG, "staffProvisioner_" + Date.now());
        const secAuth = getAuth(secApp);
        const cred = await createUserWithEmailAndPassword(secAuth, email, pass);
        await signOut(secAuth);
        await setDoc(doc(db, "roles", cred.user.uid), {{ role, email, name }});
        msgEl.style.color = "#4ade80";
        msgEl.textContent = `Created ${{role.toUpperCase()}} account for ${{email}}.`;
        e.target.reset();
      }} catch (err) {{
        msgEl.style.color = "#ef4444";
        msgEl.textContent = err.message;
      }}
    }});

    document.getElementById("pinsForm").addEventListener("submit", (e) => {{
      e.preventDefault();
      const o = document.getElementById("pinOwner").value.trim();
      const m = document.getElementById("pinManager").value.trim();
      const s = document.getElementById("pinStaff").value.trim();
      if (new Set([o, m, s]).size < 3) {{
        document.getElementById("pinSaveMsg").textContent = "All three 6-digit PINs must be different.";
        return;
      }}
      state.pins = {{ owner: o, manager: m, staff: s }};
      document.getElementById("pinSaveMsg").textContent = "Local 6-digit PINs updated on this device!";
      saveLocalState();
    }});

    function downloadCsv(filename, headers, rows) {{
      const esc = (v) => `"${{String(v ?? "").replace(/"/g, '""')}}"`;
      const csv = [headers.join(","), ...rows.map(r => headers.map(h => esc(r[h])).join(","))].join("\\n");
      const blob = new Blob(["\\uFEFF" + csv], {{ type: "text/csv;charset=utf-8;" }});
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = filename;
      a.click();
    }}

    function exportSpreadsheet(xlsxFilename, sheetName, headers, rows) {{
      const safeHeaders = headers && headers.length ? headers : ["No Data"];
      const normalized = (rows || []).map(r => {{
        const obj = {{}};
        safeHeaders.forEach(h => {{ obj[h] = r && r[h] !== undefined && r[h] !== null ? r[h] : ""; }});
        return obj;
      }});
      if (typeof window.XLSX !== "undefined" && window.XLSX && window.XLSX.utils && window.XLSX.writeFile) {{
        const ws = window.XLSX.utils.json_to_sheet(normalized, {{ header: safeHeaders }});
        ws["!cols"] = safeHeaders.map(h => ({{ wch: Math.min(36, Math.max(12, String(h).length + 4)) }}));
        const wb = window.XLSX.utils.book_new();
        window.XLSX.utils.book_append_sheet(wb, ws, String(sheetName || "Sheet1").slice(0, 31));
        window.XLSX.writeFile(wb, xlsxFilename);
        return;
      }}
      downloadCsv(xlsxFilename.replace(/\\.xlsx$/i, ".csv"), safeHeaders, normalized);
    }}

    const TAB_TITLES = {{
      orders: "Orders & Quick Sale",
      billbook: "Bill Book & GST Tax Invoice",
      inventory: "Product Catalog, Rates & Stock",
      alerts: "Low-Stock Reorder Alerts",
      visitors: "Storefront Visitors & Geo Logs",
      reviews: "Customer Reviews & Showroom Visit Code",
      team: "Team Accounts & Role PINs",
      cms_profile: "Shop Profile, Address, UPI & GSTIN",
      cms_visuals: "Banners, Trust Strip & Social Links",
      cms_sections: "Website Sections Layout (On / Off)"
    }};

    function setMobileDrawer(open) {{
      const sb = document.getElementById("adminSidebar");
      const bd = document.getElementById("sidebarBackdrop");
      if (sb) sb.classList.toggle("open", !!open);
      if (bd) bd.classList.toggle("open", !!open);
    }}

    document.getElementById("mobileMenuBtn")?.addEventListener("click", () => {{
      const sb = document.getElementById("adminSidebar");
      setMobileDrawer(!(sb && sb.classList.contains("open")));
    }});
    document.getElementById("sidebarBackdrop")?.addEventListener("click", () => setMobileDrawer(false));

    document.querySelectorAll("[data-tab]").forEach(btn => {{
      btn.addEventListener("click", () => {{
        activeTab = btn.dataset.tab;
        setMobileDrawer(false);
        renderTabs();
      }});
    }});

    function renderTabs() {{
      const canMgr = activeRole === "owner" || activeRole === "manager";
      const isOwn = activeRole === "owner";
      document.querySelectorAll("[data-tab]").forEach(b => b.classList.toggle("active", b.dataset.tab === activeTab));
      const secTitle = document.getElementById("activeSectionTitle");
      if (secTitle) secTitle.textContent = TAB_TITLES[activeTab] || "SS Admin Console";
      const kpi = document.getElementById("kpiGrid");
      if (kpi) kpi.style.display = (activeTab === "orders" || activeTab === "alerts") ? "" : "none";
      document.getElementById("ordersPanel").style.display = activeTab === "orders" ? "" : "none";
      document.getElementById("billbookPanel").style.display = (activeTab === "billbook" && canMgr) ? "" : "none";
      document.getElementById("inventoryPanel").style.display = activeTab === "inventory" ? "" : "none";
      document.getElementById("alertsPanel").style.display = activeTab === "alerts" ? "" : "none";
      document.getElementById("visitorsPanel").style.display = (activeTab === "visitors" && canMgr) ? "" : "none";
      document.getElementById("reviewsPanel").style.display = (activeTab === "reviews" && canMgr) ? "" : "none";
      document.getElementById("teamPanel").style.display = (activeTab === "team" && isOwn) ? "" : "none";
      document.getElementById("cmsProfilePanel").style.display = (activeTab === "cms_profile" && isOwn) ? "" : "none";
      document.getElementById("cmsVisualsPanel").style.display = (activeTab === "cms_visuals" && isOwn) ? "" : "none";
      document.getElementById("cmsSectionsPanel").style.display = (activeTab === "cms_sections" && isOwn) ? "" : "none";
    }}

    // Bill Book & GST Invoice Logic
    function nextBillNumber() {{
      const year = new Date().getFullYear();
      const count = (state.bills || []).length + 1;
      return `SSE-${{year}}-${{String(count).padStart(3, "0")}}`;
    }}

    function computeBillTotals() {{
      const taxMode = document.getElementById("billTaxMode").value;
      let subtotal = 0, taxTotal = 0, grandTotal = 0;
      const computed = draftBillLines.map(line => {{
        const rate = Number(line.rate || 0);
        const qty = Number(line.qty || 1);
        const gst = Number(line.gstPct || 0);
        const lineGross = rate * qty;
        let taxable, tax, total;
        if (taxMode === "INCLUSIVE") {{
          taxable = gst > 0 ? lineGross / (1 + gst / 100) : lineGross;
          tax = lineGross - taxable;
          total = lineGross;
        }} else {{
          taxable = lineGross;
          tax = lineGross * (gst / 100);
          total = taxable + tax;
        }}
        subtotal += taxable;
        taxTotal += tax;
        grandTotal += total;
        return {{ ...line, taxable: Math.round(taxable * 100) / 100, tax: Math.round(tax * 100) / 100, total: Math.round(total * 100) / 100 }};
      }});
      return {{
        computed,
        subtotal: Math.round(subtotal * 100) / 100,
        taxTotal: Math.round(taxTotal * 100) / 100,
        grandTotal: Math.round(grandTotal)
      }};
    }}

    function renderBillBook() {{
      if (activeRole !== "owner" && activeRole !== "manager") return;
      const sel = document.getElementById("billSkuSelect");
      if (sel) {{
        sel.innerHTML = state.items.map(i =>
          `<option value="${{i["Master SKU"]}}">${{i["Item Name"]}} — Rs. ${{i["Selling Price"] || 0}} (GST ${{i["GST %"] || 18}}%)</option>`
        ).join("");
      }}
      if (!document.getElementById("billNoIn").value) document.getElementById("billNoIn").value = nextBillNumber();
      if (!document.getElementById("billDateIn").value) document.getElementById("billDateIn").value = new Date().toISOString().slice(0, 10);

      const saleChannel = document.getElementById("billChannel").value;
      const payMode = document.getElementById("billPayMode").value;
      document.getElementById("pvBillNo").textContent = document.getElementById("billNoIn").value || "-";
      document.getElementById("pvBillDate").textContent = document.getElementById("billDateIn").value || "-";
      document.getElementById("pvSaleChannel").textContent = saleChannel + " Sale";
      document.getElementById("pvPayStatus").textContent = document.getElementById("billPayStatus").value;
      document.getElementById("pvPayMode").textContent = payMode;
      document.getElementById("pvCust").textContent = document.getElementById("billCustIn").value || "-";
      document.getElementById("pvPhone").textContent = document.getElementById("billPhoneIn").value || "-";
      document.getElementById("pvArea").textContent = document.getElementById("billAreaIn").value || "-";
      const cgstin = document.getElementById("billGstinIn").value.trim();
      document.getElementById("pvCustGstin").textContent = cgstin ? `| Customer GSTIN: ${{cgstin}}` : "";

      const {{ computed, subtotal, taxTotal, grandTotal }} = computeBillTotals();
      const splitBox = document.getElementById("billSplitBox");
      const isSplit = payMode === "Split (2-Part)";
      splitBox.style.display = isSplit ? "flex" : "none";
      let cashAmt = 0, onlineAmt = 0;
      if (payMode === "Cash") {{
        cashAmt = grandTotal;
      }} else if (isSplit) {{
        cashAmt = Math.max(0, Number(document.getElementById("billCashIn").value || 0));
        onlineAmt = Math.max(0, Number(document.getElementById("billOnlineIn").value || 0));
        document.getElementById("billSplitHint").textContent = `Bill Total: Rs. ${{grandTotal}} | Entered: Rs. ${{cashAmt + onlineAmt}}`;
      }} else {{
        onlineAmt = grandTotal;
      }}
      const refVal = document.getElementById("billRefIn").value.trim();
      document.getElementById("pvPaySplitLine").textContent =
        `Collection: Cash Rs. ${{cashAmt}} | Online / UPI Rs. ${{onlineAmt}}` + (refVal ? ` | Ref/UTR: ${{refVal}}` : "");

      document.getElementById("billLinesBody").innerHTML = computed.length
        ? computed.map((l, idx) => `<tr>
            <td>${{idx + 1}}</td>
            <td><strong>${{l.name}}</strong><br><small>SKU: ${{l.sku}} | HSN: ${{l.hsnCode}}</small></td>
            <td>${{l.qty}}</td>
            <td>Rs. ${{l.rate}}</td>
            <td>${{l.gstPct}}%</td>
            <td>Rs. ${{l.tax.toFixed(2)}}</td>
            <td><strong>Rs. ${{l.total.toFixed(2)}}</strong></td>
            <td class="no-print"><button type="button" class="qty-btn" onclick="removeBillLine(${{idx}})">x</button></td>
          </tr>`).join("")
        : `<tr><td colspan="8" style="color:#64748b;">Add items above or click 'Bill' on any order.</td></tr>`;

      document.getElementById("pvSub").textContent = `Rs. ${{subtotal.toFixed(2)}}`;
      document.getElementById("pvTax").textContent = `Rs. ${{taxTotal.toFixed(2)}}`;
      document.getElementById("pvGrand").textContent = `Rs. ${{grandTotal}}`;

      const hBody = document.getElementById("billsHistoryBody");
      hBody.innerHTML = (state.bills || []).length
        ? state.bills.map((b, idx) => {{
            const bCash = Number(b.cashAmount || 0);
            const bOnl = Number(b.onlineAmount || 0);
            const collLabel = b.payMode === "Split (2-Part)"
              ? `Split (Cash Rs.${{bCash}} + Onl Rs.${{bOnl}})`
              : (b.payMode || "Online / UPI");
            return `<tr>
              <td><strong>${{b.billNo}}</strong></td>
              <td>${{b.date}}</td>
              <td>${{b.saleChannel || "Offline"}}</td>
              <td>${{b.custName}}<br><small style="color:var(--muted);">${{b.custArea || ""}}</small></td>
              <td>${{collLabel}}</td>
              <td><strong>Rs. ${{b.grandTotal}}</strong></td>
              <td>${{b.payStatus}}</td>
              <td><button type="button" class="btn btn-outline" style="padding:3px 8px;font-size:0.75rem;" onclick="loadBillToPreview(${{idx}})">View / PDF</button></td>
            </tr>`;
          }}).join("")
        : `<tr><td colspan="8" style="color:var(--muted);">No bills saved yet.</td></tr>`;
    }}

    window.removeBillLine = function(idx) {{
      draftBillLines.splice(idx, 1);
      renderBillBook();
    }};

    window.loadBillToPreview = function(idx) {{
      const b = (state.bills || [])[idx];
      if (!b) return;
      document.getElementById("billNoIn").value = b.billNo || "";
      document.getElementById("billDateIn").value = b.date || "";
      document.getElementById("billChannel").value = b.saleChannel || "Offline";
      document.getElementById("billCustIn").value = b.custName || "";
      document.getElementById("billPhoneIn").value = b.custPhone || "";
      document.getElementById("billAreaIn").value = b.custArea || "";
      document.getElementById("billGstinIn").value = b.custGstin || "";
      document.getElementById("billPayMode").value = b.payMode || "Online / UPI";
      document.getElementById("billCashIn").value = b.cashAmount ?? 0;
      document.getElementById("billOnlineIn").value = b.onlineAmount ?? 0;
      document.getElementById("billPayStatus").value = b.payStatus || "Paid";
      document.getElementById("billRefIn").value = b.payRef || "";
      document.getElementById("billTaxMode").value = b.taxMode || "INCLUSIVE";
      draftBillLines = (b.items || []).map(x => ({{ ...x }}));
      renderBillBook();
    }};

    window.billFromOrder = function(idx) {{
      const o = state.orders[idx];
      if (!o) return;
      const item = state.items.find(x => x["Master SKU"] === o.sku) || {{}};
      const split = getOrderCollectionSplit(o);
      document.getElementById("billNoIn").value = nextBillNumber();
      document.getElementById("billDateIn").value = o.date || new Date().toISOString().slice(0, 10);
      document.getElementById("billChannel").value = o.saleChannel || "Online";
      document.getElementById("billCustIn").value = o.cust || "";
      document.getElementById("billPhoneIn").value = o.customerPhone || "";
      document.getElementById("billAreaIn").value = o.area || "";
      document.getElementById("billPayMode").value = (o.pay === "Cash" || o.pay === "Split (2-Part)") ? o.pay : "Online / UPI";
      document.getElementById("billCashIn").value = split.cash;
      document.getElementById("billOnlineIn").value = split.online;
      document.getElementById("billRefIn").value = o.payRef || "";
      document.getElementById("billPayStatus").value = (o.status || "").includes("Paid") ? "Paid" : "Pending";
      draftBillLines = [{{
        sku: o.sku,
        name: o.item,
        hsnCode: String(item["HSN Code"] || "0000"),
        qty: Number(o.qty || 1),
        rate: Number(o.qty ? (o.amount / o.qty) : (item["Selling Price"] || 0)),
        gstPct: Number(item["GST %"] || 18)
      }}];
      activeTab = "billbook";
      renderTabs();
      renderBillBook();
    }};

    document.getElementById("billAddLineBtn").addEventListener("click", () => {{
      const sku = document.getElementById("billSkuSelect").value;
      const qty = Math.max(1, parseInt(document.getElementById("billQtyIn").value || "1", 10));
      const item = state.items.find(x => x["Master SKU"] === sku);
      if (!item) return;
      draftBillLines.push({{
        sku,
        name: item["Item Name"],
        hsnCode: String(item["HSN Code"] || "0000"),
        qty,
        rate: Number(item["Selling Price"] || 0),
        gstPct: Number(item["GST %"] || 18)
      }});
      renderBillBook();
    }});

    ["billNoIn","billDateIn","billChannel","billCustIn","billPhoneIn","billAreaIn","billGstinIn","billTaxMode","billPayMode","billPayStatus","billRefIn","billOnlineIn"].forEach(id => {{
      const el = document.getElementById(id);
      if (el) el.addEventListener("input", renderBillBook);
      if (el) el.addEventListener("change", renderBillBook);
    }});

    document.getElementById("billCashIn").addEventListener("input", () => {{
      const {{ grandTotal }} = computeBillTotals();
      const c = Math.max(0, Number(document.getElementById("billCashIn").value || 0));
      if (grandTotal >= c) document.getElementById("billOnlineIn").value = grandTotal - c;
      renderBillBook();
    }});

    function getBillSplitAmounts(grandTotal) {{
      const payMode = document.getElementById("billPayMode").value;
      if (payMode === "Cash") return {{ cashAmount: grandTotal, onlineAmount: 0 }};
      if (payMode === "Split (2-Part)") {{
        return {{
          cashAmount: Math.max(0, Number(document.getElementById("billCashIn").value || 0)),
          onlineAmount: Math.max(0, Number(document.getElementById("billOnlineIn").value || 0))
        }};
      }}
      return {{ cashAmount: 0, onlineAmount: grandTotal }};
    }}

    document.getElementById("billSaveBtn").addEventListener("click", async () => {{
      const banner = document.getElementById("billBanner");
      const billNo = document.getElementById("billNoIn").value.trim().replace(/[/\\s]+/g, "-");
      const custName = document.getElementById("billCustIn").value.trim();
      if (!billNo || !custName || !draftBillLines.length) {{
        banner.className = "status-banner err";
        banner.textContent = "Enter Bill No, Customer Name, and at least 1 item.";
        return;
      }}
      const {{ computed, subtotal, taxTotal, grandTotal }} = computeBillTotals();
      const saleChannel = document.getElementById("billChannel").value;
      const payMode = document.getElementById("billPayMode").value;
      const {{ cashAmount, onlineAmount }} = getBillSplitAmounts(grandTotal);
      const payload = {{
        billNo,
        date: document.getElementById("billDateIn").value || new Date().toISOString().slice(0, 10),
        saleChannel,
        custName,
        custPhone: document.getElementById("billPhoneIn").value.trim(),
        custArea: document.getElementById("billAreaIn").value.trim(),
        custGstin: document.getElementById("billGstinIn").value.trim(),
        payMode,
        cashAmount,
        onlineAmount,
        payRef: document.getElementById("billRefIn").value.trim(),
        payStatus: document.getElementById("billPayStatus").value,
        taxMode: document.getElementById("billTaxMode").value,
        items: computed,
        subtotal,
        taxTotal,
        grandTotal,
        createdBy: mode === "cloud" ? currentUser.uid : activeRole,
      }};
      try {{
        if (mode === "cloud") {{
          await setDoc(doc(db, "invoices", billNo), {{ ...payload, updatedAt: serverTimestamp() }});
        }} else {{
          state.bills = state.bills || [];
          const existing = state.bills.findIndex(b => b.billNo === billNo);
          if (existing >= 0) state.bills[existing] = payload;
          else state.bills.unshift(payload);
          saveLocalState();
        }}
        banner.className = "status-banner ok";
        banner.textContent = `Successful! Bill ${{billNo}} (Rs. ${{grandTotal}}) saved to Bill Book.`;
      }} catch (err) {{
        banner.className = "status-banner err";
        banner.textContent = "Save bill failed: " + err.message;
      }}
    }});

    function buildInvoicePdfDoc() {{
      if (!window.jspdf || !window.jspdf.jsPDF) return null;
      const {{ jsPDF }} = window.jspdf;
      const pdf = new jsPDF({{ unit: "mm", format: "a4" }});
      const billNo = document.getElementById("billNoIn").value.trim() || "SSE-BILL";
      const dateStr = document.getElementById("billDateIn").value || "";
      const saleChannel = document.getElementById("billChannel").value;
      const custName = document.getElementById("billCustIn").value.trim() || "Customer";
      const custPhone = document.getElementById("billPhoneIn").value.trim() || "-";
      const custArea = document.getElementById("billAreaIn").value.trim() || "-";
      const custGstin = document.getElementById("billGstinIn").value.trim();
      const payMode = document.getElementById("billPayMode").value;
      const payStatus = document.getElementById("billPayStatus").value;
      const payRef = document.getElementById("billRefIn").value.trim();
      const {{ computed, subtotal, taxTotal, grandTotal }} = computeBillTotals();
      const {{ cashAmount, onlineAmount }} = getBillSplitAmounts(grandTotal);

      let y = 16;
      pdf.setFont("helvetica", "bold");
      pdf.setFontSize(16);
      pdf.text("{shop_name}", 14, y);
      pdf.setFontSize(12);
      pdf.text("TAX INVOICE / BILL", 196, y, {{ align: "right" }});

      y += 6;
      pdf.setFont("helvetica", "normal");
      pdf.setFontSize(9);
      pdf.text("{address_esc}", 14, y);
      pdf.text(`Bill No: ${{billNo}}`, 196, y, {{ align: "right" }});
      y += 5;
      pdf.text(`Phone: {wa_esc} | GSTIN: {gstin_esc} | UPI: {upi_esc}`, 14, y);
      pdf.text(`Date: ${{dateStr}} | ${{saleChannel}} Sale`, 196, y, {{ align: "right" }});
      y += 5;
      pdf.text(`Status: ${{payStatus}} (${{payMode}})`, 196, y, {{ align: "right" }});

      y += 4;
      pdf.setLineWidth(0.5);
      pdf.line(14, y, 196, y);
      y += 7;
      pdf.setFont("helvetica", "bold");
      pdf.text(`Billed To: ${{custName}}`, 14, y);
      pdf.setFont("helvetica", "normal");
      pdf.text(`Mobile: ${{custPhone}} | Area: ${{custArea}}${{custGstin ? " | GSTIN: " + custGstin : ""}}`, 14, y + 5);
      pdf.text(`Collection: Cash Rs. ${{cashAmount}} | Online/UPI Rs. ${{onlineAmount}}${{payRef ? " | Ref: " + payRef : ""}}`, 14, y + 10);
      y += 16;

      pdf.setFillColor(241, 245, 249);
      pdf.rect(14, y - 4, 182, 7, "F");
      pdf.setFont("helvetica", "bold");
      pdf.text("#", 16, y);
      pdf.text("Item & HSN", 24, y);
      pdf.text("Qty", 118, y, {{ align: "right" }});
      pdf.text("Rate", 138, y, {{ align: "right" }});
      pdf.text("GST%", 154, y, {{ align: "right" }});
      pdf.text("Tax", 174, y, {{ align: "right" }});
      pdf.text("Total", 194, y, {{ align: "right" }});
      y += 7;
      pdf.setFont("helvetica", "normal");

      computed.forEach((l, idx) => {{
        if (y > 265) {{ pdf.addPage(); y = 20; }}
        const label = `${{l.name}} (HSN: ${{l.hsnCode}})`.slice(0, 48);
        pdf.text(String(idx + 1), 16, y);
        pdf.text(label, 24, y);
        pdf.text(String(l.qty), 118, y, {{ align: "right" }});
        pdf.text(`Rs.${{l.rate}}`, 138, y, {{ align: "right" }});
        pdf.text(`${{l.gstPct}}%`, 154, y, {{ align: "right" }});
        pdf.text(`${{l.tax.toFixed(2)}}`, 174, y, {{ align: "right" }});
        pdf.setFont("helvetica", "bold");
        pdf.text(`Rs.${{l.total.toFixed(2)}}`, 194, y, {{ align: "right" }});
        pdf.setFont("helvetica", "normal");
        y += 6.5;
      }});

      y += 4;
      pdf.line(120, y, 196, y);
      y += 6;
      pdf.text("Taxable Value:", 130, y);
      pdf.text(`Rs. ${{subtotal.toFixed(2)}}`, 194, y, {{ align: "right" }});
      y += 5.5;
      pdf.text("CGST + SGST:", 130, y);
      pdf.text(`Rs. ${{taxTotal.toFixed(2)}}`, 194, y, {{ align: "right" }});
      y += 6.5;
      pdf.setFont("helvetica", "bold");
      pdf.setFontSize(11);
      pdf.text("Grand Total:", 130, y);
      pdf.text(`Rs. ${{grandTotal}}`, 194, y, {{ align: "right" }});

      y += 14;
      pdf.setFont("helvetica", "normal");
      pdf.setFontSize(8.5);
      pdf.text("Authorised Signatory — {shop_name} | Thank you for your business!", 14, y);
      return {{ pdf, filename: `${{billNo}}.pdf`, billNo, custName, grandTotal }};
    }}

    document.getElementById("billPdfBtn").addEventListener("click", () => {{
      const banner = document.getElementById("billBanner");
      if (!draftBillLines.length) {{
        banner.className = "status-banner err";
        banner.textContent = "Add at least 1 item to download PDF.";
        return;
      }}
      const built = buildInvoicePdfDoc();
      if (!built) {{
        banner.className = "status-banner info";
        banner.textContent = "Offline PDF fallback: Opening Print dialog (choose Save as PDF).";
        window.print();
        return;
      }}
      built.pdf.save(built.filename);
      banner.className = "status-banner ok";
      banner.textContent = `Downloaded PDF: ${{built.filename}}`;
    }});

    document.getElementById("billSharePdfBtn").addEventListener("click", async () => {{
      const banner = document.getElementById("billBanner");
      if (!draftBillLines.length) {{
        banner.className = "status-banner err";
        banner.textContent = "Add at least 1 item before sharing PDF.";
        return;
      }}
      const built = buildInvoicePdfDoc();
      if (!built) {{
        window.print();
        return;
      }}
      const blob = built.pdf.output("blob");
      const file = new File([blob], built.filename, {{ type: "application/pdf" }});
      if (navigator.canShare && navigator.canShare({{ files: [file] }})) {{
        try {{
          await navigator.share({{
            files: [file],
            title: `${{built.billNo}} — {shop_name}`,
            text: `Tax Invoice ${{built.billNo}} for ${{built.custName}} (Rs. ${{built.grandTotal}}) — {shop_name}`
          }});
          banner.className = "status-banner ok";
          banner.textContent = `Shared ${{built.filename}} successfully!`;
          return;
        }} catch (e) {{}}
      }}
      built.pdf.save(built.filename);
      const ph = document.getElementById("billPhoneIn").value.replace(/\\D/g, "");
      const target = ph.length === 10 ? "91" + ph : ph;
      const msg = `*${{ "{shop_name}" }} - Tax Invoice PDF Ready*\\nBill No: ${{built.billNo}}\\nCustomer: ${{built.custName}}\\n*Grand Total: Rs. ${{built.grandTotal}}*\\n(Please see attached PDF ${{built.filename}})`;
      banner.className = "status-banner ok";
      banner.textContent = `Downloaded ${{built.filename}}! Attach it in the opened WhatsApp chat.`;
      window.open(`https://wa.me/${{target}}?text=${{encodeURIComponent(msg)}}`, "_blank", "noopener");
    }});

    document.getElementById("billPrintBtn").addEventListener("click", () => window.print());
    document.getElementById("billWaBtn").addEventListener("click", () => {{
      const billNo = document.getElementById("billNoIn").value || "-";
      const cust = document.getElementById("billCustIn").value || "Customer";
      const {{ computed, grandTotal }} = computeBillTotals();
      const itemsText = computed.map(l => `- ${{l.name}} x ${{l.qty}} = Rs. ${{l.total.toFixed(0)}}`).join("\\n");
      const msg = `*${{ "{shop_name}" }} - Tax Invoice*\\nBill No: ${{billNo}}\\nCustomer: ${{cust}}\\n${{itemsText}}\\n*Grand Total: Rs. ${{grandTotal}}*\\nGSTIN: {gstin_esc} | UPI: {upi_esc}`;
      const ph = document.getElementById("billPhoneIn").value.replace(/\\D/g, "");
      const target = ph.length === 10 ? "91" + ph : ph;
      window.open(`https://wa.me/${{target}}?text=${{encodeURIComponent(msg)}}`, "_blank", "noopener");
    }});
    document.getElementById("exportBillsBtn").addEventListener("click", () => {{
      const headers = ["billNo", "date", "saleChannel", "custName", "custPhone", "custArea", "payMode", "cashAmount", "onlineAmount", "payRef", "subtotal", "taxTotal", "grandTotal", "payStatus"];
      exportSpreadsheet("ss_bill_book_export.xlsx", "Bill Book", headers, state.bills || []);
    }});

    document.getElementById("invSearch").addEventListener("input", renderInventory);
    document.getElementById("invCatFilter")?.addEventListener("change", () => {{
      const subSel = document.getElementById("invSubCatFilter");
      if (subSel) subSel.value = "";
      renderInventory();
      renderReviewsPanel();
    }});
    document.getElementById("invSubCatFilter")?.addEventListener("change", renderInventory);

    function escQs(val) {{
      return String(val || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
    }}

    function resolveOpsImg(rawImg) {{
      const s = String(rawImg || "").trim();
      if (!s) return "";
      if (s.startsWith("data:") || s.startsWith("http") || s.startsWith("../")) return s;
      return "../" + s;
    }}

    let qsPriceMode = "all";

    window.setQsPriceMode = function(pmode, btn) {{
      qsPriceMode = pmode;
      document.querySelectorAll("#qsPriceChips .qs-chip").forEach(b => b.classList.toggle("active", b === btn));
      renderQuickSearchResults(document.getElementById("modalSearchInput")?.value || "");
    }};

    window.qsJumpSku = function(sku) {{
      const mIn = document.getElementById("modalSearchInput");
      if (mIn) mIn.value = sku;
      qsPriceMode = "all";
      document.querySelectorAll("#qsPriceChips .qs-chip").forEach((b, idx) => b.classList.toggle("active", idx === 0));
      renderQuickSearchResults(sku);
    }};

    function passQsPriceBucket(item, pmode) {{
      const p = Number(item["Selling Price"] || 0);
      if (pmode === "u2k") return p > 0 && p <= 2000;
      if (pmode === "2k5k") return p >= 2000 && p <= 5000;
      if (pmode === "5k15k") return p >= 5000 && p <= 15000;
      if (pmode === "15kplus") return p >= 15000;
      if (pmode === "blank") return p <= 0;
      return true;
    }}

    function renderQuickSearchResults(rawQuery) {{
      const q = String(rawQuery || "").trim().toLowerCase();
      const sortBy = document.getElementById("qsSortSelect")?.value || "best";
      const metaEl = document.getElementById("quickSearchMeta");
      const listEl = document.getElementById("quickSearchResults");
      if (!listEl || !metaEl) return;

      const rangeMatch = q.match(/(\\d{{3,5}})\\s*(?:-|to)\\s*(\\d{{3,5}})/i);
      const underMatch = q.match(/(?:under|below|upto|kam|max)\\s*(?:rs\\.?|₹)?\\s*(\\d{{3,5}})/i);
      const standaloneNumMatch = !rangeMatch && !underMatch && !q.includes("ss-")
        ? q.match(/(?:^|\\s)(?:rs\\.?|₹)?(\\d{{3,5}})(?:\\s|$)/i)
        : null;
      const minPrice = rangeMatch ? Math.min(Number(rangeMatch[1]), Number(rangeMatch[2])) : 0;
      const maxPrice = rangeMatch ? Math.max(Number(rangeMatch[1]), Number(rangeMatch[2])) : (underMatch ? Number(underMatch[1]) : 0);
      const targetPrice = (standaloneNumMatch && !/^0\\d+$/.test(standaloneNumMatch[1]) && Number(standaloneNumMatch[1]) >= 250)
        ? Number(standaloneNumMatch[1])
        : 0;
      const textQuery = q
        .replace(/(\\d{{3,5}})\\s*(?:-|to)\\s*(\\d{{3,5}})/gi, " ")
        .replace(/(?:under|below|upto|kam|max)\\s*(?:rs\\.?|₹)?\\s*(\\d{{3,5}})/gi, " ")
        .replace(targetPrice ? new RegExp("\\\\b" + targetPrice + "\\\\b", "g") : /$^/, " ")
        .trim();

      let matches = state.items.filter(item => passQsPriceBucket(item, qsPriceMode));
      if (maxPrice > 0) {{
        matches = matches.filter(item => {{
          const p = Number(item["Selling Price"] || 0);
          return p > 0 && (minPrice > 0 ? (p >= minPrice && p <= maxPrice) : (p <= maxPrice));
        }});
      }}

      if (q) {{
        matches = matches
          .map(item => {{
            const sku = String(item["Master SKU"] || "").toLowerCase();
            const sell = Number(item["Selling Price"] || 0);
            const hay = `${{sku}} ${{item["Item Name"] || ""}} ${{item.Brand || ""}} ${{item.Category || ""}} ${{item["Customer Description"] || ""}}`.toLowerCase();
            let score = 0;
            if (textQuery) {{
              if (sku === textQuery) score += 120;
              else if (sku.includes(textQuery)) score += 45;
              if (hay.includes(textQuery)) score += 18;
              const parts = textQuery.split(/\\s+/).filter(Boolean);
              if (parts.length && parts.every(p => hay.includes(p))) score += 12;
            }} else if (targetPrice > 0) {{
              if (sku.includes(String(targetPrice))) score += 50;
              if (sell > 0 && Math.abs(sell - targetPrice) <= Math.max(1500, targetPrice * 0.55)) {{
                score += Math.max(5, 45 - Math.round(Math.abs(sell - targetPrice) / Math.max(50, targetPrice * 0.02)));
              }}
            }} else if (maxPrice > 0) {{
              score += 20;
            }}
            if (textQuery && targetPrice > 0 && score > 0 && sell > 0) {{
              score += Math.max(0, 20 - Math.round(Math.abs(sell - targetPrice) / Math.max(100, targetPrice * 0.05)));
            }}
            return {{ item, score, diff: targetPrice > 0 && sell > 0 ? Math.abs(sell - targetPrice) : 0 }};
          }})
          .filter(x => x.score > 0)
          .sort((a, b) => b.score - a.score || a.diff - b.diff)
          .map(x => x.item);
      }}

      if (sortBy === "price_asc") {{
        matches = [...matches].sort((a, b) => (Number(a["Selling Price"] || 0) || 9e9) - (Number(b["Selling Price"] || 0) || 9e9));
      }} else if (sortBy === "price_desc") {{
        matches = [...matches].sort((a, b) => Number(b["Selling Price"] || 0) - Number(a["Selling Price"] || 0));
      }} else if (sortBy === "stock_desc") {{
        matches = [...matches].sort((a, b) => Number(b["Stock Qty"] || 0) - Number(a["Stock Qty"] || 0));
      }} else if (!q && qsPriceMode !== "all" && qsPriceMode !== "blank") {{
        matches = [...matches].sort((a, b) => Number(a["Selling Price"] || 0) - Number(b["Selling Price"] || 0));
      }}

      const modeHint = targetPrice > 0
        ? ` (Suggested closest to Rs. ${{targetPrice}})`
        : (maxPrice > 0 ? ` (Price Range: Rs. ${{minPrice || 1}} - Rs. ${{maxPrice}})` : "");
      metaEl.textContent = q
        ? `Found ${{matches.length}} match(es) for "${{rawQuery}}"${{modeHint}}`
        : `Showing ${{Math.min(matches.length, 15)}} of ${{matches.length}} items`;

      if (!matches.length) {{
        listEl.innerHTML = `<div class="qs-item"><div class="sub">No product matched "${{escQs(rawQuery)}}". Try SKU (<code>SS-SEC-001</code>), price (<code>2000</code>, <code>under 5000</code>), or tap a Price Filter chip above.</div></div>`;
        return;
      }}

      const isOwner = activeRole === "owner";
      const canStock = activeRole === "owner" || activeRole === "manager";
      const shown = matches.slice(0, 15);
      listEl.innerHTML = shown.map(item => {{
        const sku = item["Master SKU"] || "";
        const qty = Number(item["Stock Qty"] || 0);
        const mrp = Number(item["MRP"] || 0);
        const disc = Number(item["Discount %"] || 0);
        const sell = Number(item["Selling Price"] || 0);
        const cost = Number(item["Cost Price"] || 0);
        const margin = (sell > 0 && cost > 0) ? (sell - cost) : 0;
        const imgSrc = resolveOpsImg(item["Image"]);
        const priceStr = sell > 0 ? `Rs. ${{sell}}` : "Blank (Ask Rate)";

        let similarHtml = "";
        if (shown.length <= 2 && sell > 0) {{
          const lo = sell * 0.65;
          const hi = sell * 1.35;
          const alts = state.items
            .filter(other => other["Master SKU"] !== sku && Number(other["Selling Price"] || 0) >= lo && Number(other["Selling Price"] || 0) <= hi)
            .sort((a, b) => Math.abs(Number(a["Selling Price"]) - sell) - Math.abs(Number(b["Selling Price"]) - sell))
            .slice(0, 3);
          if (alts.length) {{
            similarHtml = `<div class="qs-alt-box">
              <div style="font-size:0.75rem;font-weight:700;color:var(--primary);">Similar Price Suggestions (Around Rs. ${{sell}}):</div>
              ${{alts.map(a => `<button type="button" class="qs-alt-pill" onclick="qsJumpSku('${{escQs(a["Master SKU"])}}')">
                <span><strong>${{escQs(a["Master SKU"])}}</strong> &bull; ${{escQs(a["Item Name"])}}</span>
                <strong style="color:#4ade80;white-space:nowrap;">Rs. ${{a["Selling Price"]}}</strong>
              </button>`).join("")}}
            </div>`;
          }}
        }}

        return `<div class="qs-item">
          <div class="qs-head">
            ${{imgSrc ? `<img src="${{escQs(imgSrc)}}" alt="${{escQs(sku)}}" />` : ""}}
            <div style="flex:1;min-width:0;">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;">
                <span class="badge" style="color:var(--primary);border-color:var(--primary);">${{escQs(sku)}}</span>
                <span class="badge ${{qty <= BUFFER_MAX ? "low" : "ok"}}">Stock: ${{qty}} pcs</span>
              </div>
              <div style="font-weight:700;font-size:0.96rem;margin-top:4px;">${{escQs(item["Item Name"])}}</div>
              <div class="sub">${{escQs(item.Brand || "-")}} &bull; ${{escQs(item.Category || "-")}}</div>
            </div>
          </div>
          <div class="qs-meta-grid">
            <div><span class="sub">Selling Price</span><br><strong style="color:#4ade80;">${{priceStr}}</strong></div>
            <div><span class="sub">MRP / Disc</span><br><strong>${{mrp > 0 ? "Rs. " + mrp : "-"}} (${{disc}}%)</strong></div>
            <div><span class="sub">HSN / GST</span><br><strong>${{escQs(item["HSN Code"] || "-")}} / ${{escQs(item["GST %"] || 18)}}%</strong></div>
            ${{isOwner ? `<div><span class="sub">Cost / Profit</span><br><strong>Rs. ${{cost}} ${{margin ? "(+Rs. " + margin + ")" : ""}}</strong></div>` : ""}}
          </div>
          ${{item["Customer Description"] ? `<div class="sub" style="line-height:1.4;">${{escQs(item["Customer Description"])}}</div>` : ""}}
          <div class="qs-actions">
            ${{canStock ? `<button type="button" class="btn btn-outline" style="padding:6px 9px;font-size:0.76rem;" onclick="qsAdjStock('${{escQs(sku)}}', -1)">Stock -1</button><button type="button" class="btn btn-outline" style="padding:6px 9px;font-size:0.76rem;" onclick="qsAdjStock('${{escQs(sku)}}', 1)">Stock +1</button>` : ""}}
            <button type="button" class="btn btn-green" style="padding:6px 10px;font-size:0.76rem;" onclick="qsQuickOrder('${{escQs(sku)}}')">Use in Order / Sale</button>
            <button type="button" class="btn" style="padding:6px 10px;font-size:0.76rem;" onclick="qsOpenInInventory('${{escQs(sku)}}')">Open in Inventory</button>
            <button type="button" class="btn btn-outline" style="padding:6px 10px;font-size:0.76rem;" onclick="qsCopyDetails('${{escQs(sku)}}', this)">Copy Rate</button>
            ${{isOwner ? `<button type="button" class="btn btn-red" style="padding:6px 10px;font-size:0.76rem;" onclick="deleteProduct('${{escQs(sku)}}', true)">Delete Item</button>` : ""}}
          </div>
          ${{similarHtml}}
        </div>`;
      }}).join("");
    }}

    function openQuickSearch(initialQuery = "") {{
      const modal = document.getElementById("quickSearchModal");
      const mIn = document.getElementById("modalSearchInput");
      if (!modal || !mIn) return;
      mIn.value = initialQuery;
      renderQuickSearchResults(initialQuery);
      modal.classList.add("open");
      setTimeout(() => mIn.focus(), 100);
    }}

    window.qsAdjStock = async function(sku, delta) {{
      await adjStock(sku, delta);
      renderQuickSearchResults(document.getElementById("modalSearchInput")?.value || "");
    }};

    window.qsQuickOrder = function(sku) {{
      document.getElementById("quickSearchModal").classList.remove("open");
      activeTab = "orders";
      renderTabs();
      const ordSel = document.getElementById("ordSku");
      if (ordSel) ordSel.value = sku;
    }};

    window.qsOpenInInventory = function(sku) {{
      document.getElementById("quickSearchModal").classList.remove("open");
      activeTab = "inventory";
      renderTabs();
      const invIn = document.getElementById("invSearch");
      if (invIn) {{
        invIn.value = sku;
        renderInventory();
      renderReviewsPanel();
      }}
    }};

    window.qsCopyDetails = async function(sku, btnEl) {{
      const item = state.items.find(x => x["Master SKU"] === sku);
      if (!item) return;
      const p = Number(item["Selling Price"] || 0);
      const txt = `${{item["Item Name"]}} (${{sku}}) - ${{p > 0 ? "Rs. " + p : "Ask Rate"}} | SS Enterprises Belsand`;
      try {{
        await navigator.clipboard.writeText(txt);
        if (btnEl) {{ btnEl.textContent = "Copied!"; setTimeout(() => {{ btnEl.textContent = "Copy Rate"; }}, 1400); }}
      }} catch (e) {{}}
    }};

    document.getElementById("openQuickSearchBtn")?.addEventListener("click", () => openQuickSearch(document.getElementById("globalSearchInput")?.value || ""));
    document.getElementById("opsSearchFab")?.addEventListener("click", () => openQuickSearch(document.getElementById("globalSearchInput")?.value || ""));
    document.getElementById("closeQuickSearchBtn")?.addEventListener("click", () => document.getElementById("quickSearchModal")?.classList.remove("open"));
    document.getElementById("globalSearchForm")?.addEventListener("submit", (e) => {{
      e.preventDefault();
      openQuickSearch(document.getElementById("globalSearchInput")?.value || "");
    }});
    document.getElementById("modalSearchForm")?.addEventListener("submit", (e) => {{
      e.preventDefault();
      renderQuickSearchResults(document.getElementById("modalSearchInput")?.value || "");
    }});
    document.getElementById("modalSearchInput")?.addEventListener("input", (e) => {{
      renderQuickSearchResults(e.target.value || "");
    }});
    document.getElementById("qsSortSelect")?.addEventListener("change", () => {{
      renderQuickSearchResults(document.getElementById("modalSearchInput")?.value || "");
    }});
    function parseCsvText(rawText) {{
      const text = String(rawText || "").replace(/^\\uFEFF/, "");
      const rows = [];
      let row = [];
      let field = "";
      let inQuotes = false;
      for (let i = 0; i < text.length; i++) {{
        const ch = text[i];
        const next = text[i + 1];
        if (inQuotes) {{
          if (ch === '"' && next === '"') {{ field += '"'; i++; }}
          else if (ch === '"') {{ inQuotes = false; }}
          else {{ field += ch; }}
        }} else {{
          if (ch === '"') {{ inQuotes = true; }}
          else if (ch === ",") {{ row.push(field); field = ""; }}
          else if (ch === "\\r" && next === "\\n") {{ row.push(field); rows.push(row); row = []; field = ""; i++; }}
          else if (ch === "\\n" || ch === "\\r") {{ row.push(field); rows.push(row); row = []; field = ""; }}
          else {{ field += ch; }}
        }}
      }}
      if (field.length || row.length) {{ row.push(field); rows.push(row); }}
      return rows.filter(r => r.some(c => String(c || "").trim() !== ""));
    }}

    document.getElementById("importInvInput")?.addEventListener("change", async (e) => {{
      const input = e.target;
      const file = input.files && input.files[0];
      if (!file) return;
      if (activeRole !== "owner") {{
        showInvStatus("Only Owner can import Inventory Excel / CSV.", "err");
        input.value = "";
        return;
      }}
      try {{
        showInvStatus(`Reading ${{file.name}}...`, "info");
        let matrix = [];
        if (/\\.(xlsx|xls)$/i.test(file.name)) {{
          if (typeof window.XLSX === "undefined" || !window.XLSX || !window.XLSX.read) {{
            throw new Error("Excel parser is still loading or offline. Upload a .csv file or retry online.");
          }}
          const buf = await file.arrayBuffer();
          const wb = window.XLSX.read(buf, {{ type: "array" }});
          const firstSheet = wb.SheetNames && wb.SheetNames[0];
          if (!firstSheet) throw new Error("Excel workbook has no sheets.");
          const rawMatrix = window.XLSX.utils.sheet_to_json(wb.Sheets[firstSheet], {{ header: 1, defval: "" }});
          matrix = (rawMatrix || []).filter(r => Array.isArray(r) && r.some(c => String(c || "").trim() !== ""));
        }} else {{
          const csvText = await file.text();
          matrix = parseCsvText(csvText);
        }}
        if (matrix.length < 2) {{
          throw new Error("Spreadsheet file has no data rows.");
        }}
        const headers = matrix[0].map(h => String(h || "").trim().toLowerCase());
        const findCol = (...names) => {{
          for (const n of names) {{
            const idx = headers.indexOf(n);
            if (idx !== -1) return idx;
          }}
          return -1;
        }};
        const idxSku = findCol("master sku", "sku");
        if (idxSku === -1) {{
          throw new Error("Missing 'Master SKU' (or 'sku') column in spreadsheet header.");
        }}
        const idxName = findCol("item name", "name", "title");
        const idxBrand = findCol("brand");
        const idxCat = findCol("category");
        const idxSubCat = findCol("sub-category", "subcategory", "sub category");
        const idxDesc = findCol("customer description", "description");
        const idxQty = findCol("stock qty", "stock", "qty");
        const idxBuf = findCol("buffer qty", "buffer");
        const idxCost = findCol("cost price", "cost");
        const idxMrp = findCol("mrp");
        const idxDisc = findCol("discount %", "discount", "disc %", "disc");
        const idxSell = findCol("selling price", "selling", "price", "dealer rate");
        const idxHsn = findCol("hsn code", "hsn");
        const idxGst = findCol("gst %", "gst");
        const idxImg = findCol("image", "imageurl");

        const existingMap = new Map(state.items.map(it => [String(it["Master SKU"] || "").trim(), it]));
        let updatedCount = 0;
        let addedCount = 0;
        const parsedRows = [];

        for (let r = 1; r < matrix.length; r++) {{
          const cols = matrix[r];
          const sku = String(cols[idxSku] || "").trim().replace(/[/\\s]+/g, "-");
          if (!sku) continue;
          const base = existingMap.get(sku) || {{}};
          const isNew = !existingMap.has(sku);
          const getVal = (idx, fallback = "") => (idx !== -1 && cols[idx] !== undefined && String(cols[idx]).trim() !== "" ? String(cols[idx]).trim() : String(fallback || ""));

          const mrp = Math.max(0, Number(getVal(idxMrp, base["MRP"] || 0)) || 0);
          const disc = Math.min(100, Math.max(0, Number(getVal(idxDisc, base["Discount %"] || 0)) || 0));
          const explicitSell = idxSell !== -1 && String(cols[idxSell] || "").trim() !== "" ? Math.max(0, Number(cols[idxSell]) || 0) : null;
          const selling = explicitSell !== null ? explicitSell : (mrp > 0 ? Math.round(mrp * (1 - disc / 100)) : Number(base["Selling Price"] || 0));
          const cost = Math.max(0, Number(getVal(idxCost, base["Cost Price"] || 0)) || 0);
          const qty = Math.max(0, parseInt(getVal(idxQty, base["Stock Qty"] ?? 0), 10) || 0);
          const buf = Math.max(0, parseInt(getVal(idxBuf, base["Buffer Qty"] ?? BUFFER_MAX), 10) || BUFFER_MAX);

          const merged = {{
            ...base,
            "Master SKU": sku,
            "Item Name": getVal(idxName, base["Item Name"] || sku),
            "Brand": getVal(idxBrand, base["Brand"] || ""),
            "Category": getVal(idxCat, base["Category"] || "Electronics & Accessories"),
            "Sub-Category": getVal(idxSubCat, base["Sub-Category"] || base.subCategory || ""),
            "Customer Description": getVal(idxDesc, base["Customer Description"] || ""),
            "Stock Qty": String(qty),
            "Buffer Qty": String(buf),
            "Cost Price": String(cost),
            "MRP": mrp > 0 ? String(mrp) : "",
            "Discount %": String(disc),
            "Selling Price": selling > 0 ? String(selling) : "",
            "HSN Code": getVal(idxHsn, base["HSN Code"] || "0000"),
            "GST %": getVal(idxGst, base["GST %"] || "18"),
            "Data Mode": selling > 0 ? "LIVE" : (base["Data Mode"] || "LIVE"),
            "Image": getVal(idxImg, base["Image"] || "")
          }};
          parsedRows.push({{ merged, mrp, disc, selling, cost, qty, buf, isNew }});
          if (isNew) addedCount++;
          else updatedCount++;
        }}

        if (!parsedRows.length) {{
          throw new Error("No valid product rows with SKU found in Excel/CSV.");
        }}

        if (mode === "cloud") {{
          for (let start = 0; start < parsedRows.length; start += 200) {{
            const chunk = parsedRows.slice(start, start + 200);
            const batch = writeBatch(db);
            chunk.forEach(({{ merged, mrp, disc, selling, cost, qty, buf }}) => {{
              const sku = merged["Master SKU"];
              batch.set(doc(db, "inventory", sku), {{
                sku,
                name: merged["Item Name"],
                brand: merged["Brand"],
                category: merged["Category"],
                mrp,
                discountPct: disc,
                sellingPrice: selling,
                stockQty: qty,
                bufferQty: buf,
                hsnCode: merged["HSN Code"],
                gstPct: Number(merged["GST %"] || 18),
                dataMode: "LIVE",
                imageUrl: merged["Image"],
                description: merged["Customer Description"] || "",
                deleted: false,
                updatedAt: serverTimestamp()
              }}, {{ merge: true }});
              batch.set(doc(db, "inventory_private", sku), {{ sku, costPrice: cost, updatedAt: serverTimestamp() }}, {{ merge: true }});
            }});
            await batch.commit();
          }}
        }} else {{
          const impSkus = new Set(parsedRows.map(x => x.merged["Master SKU"]));
          state.deletedSkus = (state.deletedSkus || []).filter(s => !impSkus.has(s));
          parsedRows.forEach(({{ merged }}) => {{
            existingMap.set(merged["Master SKU"], merged);
          }});
          state.items = [...existingMap.values()];
          saveLocalState();
        }}

        render();
        showInvStatus(`Successful! Imported ${{parsedRows.length}} product(s) from Excel/CSV (${{updatedCount}} updated, ${{addedCount}} added) — ${{mode === "cloud" ? "Synced to Cloud & Live Website" : "Saved Locally"}}.`, "ok");
      }} catch (err) {{
        showInvStatus(`Import failed: ${{err.message}}`, "err");
      }} finally {{
        input.value = "";
      }}
    }});

    document.getElementById("exportInvBtn").addEventListener("click", () => {{
      const exportRows = (state.items || []).map(it => ({{
        ...it,
        "Sub-Category": getOpsSubCategory(it)
      }}));
      const baseKeys = Object.keys(state.items[0] || {{}});
      const headers = [];
      baseKeys.forEach(k => {{
        if (!headers.includes(k)) headers.push(k);
        if (k === "Category" && !headers.includes("Sub-Category")) headers.push("Sub-Category");
      }});
      if (!headers.includes("Sub-Category")) headers.push("Sub-Category");
      exportSpreadsheet("ss_catalog_inventory.xlsx", "Catalog Inventory", headers, exportRows);
    }});
    document.getElementById("exportOrdersBtn").addEventListener("click", () => {{
      const headers = ["date", "saleChannel", "sku", "item", "qty", "cust", "area", "pay", "cashAmount", "onlineAmount", "payRef", "amount", "status"];
      exportSpreadsheet("ss_daily_sales_export.xlsx", "Orders", headers, state.orders);
    }});
    document.getElementById("resetDemoBtn").addEventListener("click", () => {{
      if (confirm("Reset local demo orders and stock edits?")) {{
        localStorage.removeItem(STORAGE_KEY);
        state = loadLocalState();
        saveLocalState();
      }}
    }});

    function getVisitorRows() {{
      if (mode === "cloud" && cloudVisitors.length) return cloudVisitors;
      try {{
        return JSON.parse(localStorage.getItem("ss_enterprises_visitors_v1") || "[]");
      }} catch (e) {{
        return [];
      }}
    }}

    function renderVisitors() {{
      if (activeRole !== "owner" && activeRole !== "manager") return;
      const body = document.getElementById("visitorsBody");
      if (!body) return;
      const rows = getVisitorRows();
      if (!rows.length) {{
        body.innerHTML = `<tr><td colspan="6" style="color:var(--muted);">No storefront visits logged yet. Open the Storefront once to test Geo-IP sync.</td></tr>`;
        return;
      }}
      body.innerHTML = rows.map(v => {{
        const hasCoords = typeof v.lat === "number" && typeof v.lng === "number";
        const mapHtml = hasCoords
          ? ` <a href="https://maps.google.com/?q=${{v.lat}},${{v.lng}}" target="_blank" rel="noopener" style="color:var(--primary);text-decoration:none;font-weight:600;">Open Map</a>`
          : "";
        return `<tr>
          <td>${{v.date || "-"}}</td>
          <td><strong>${{v.city || "-"}}</strong>${{v.postal ? " (" + v.postal + ")" : ""}}</td>
          <td>${{v.region || "-"}}, ${{v.country || "-"}}</td>
          <td><code style="font-size:0.76rem;">${{v.ip || "-"}}</code></td>
          <td>${{v.action || "visit"}}${{v.sku ? " (" + v.sku + ")" : ""}}</td>
          <td><span class="badge">${{v.source || "ip-geo"}}</span>${{mapHtml}}</td>
        </tr>`;
      }}).join("");
    }}

    document.getElementById("exportVisitorsBtn").addEventListener("click", () => {{
      const headers = ["date", "city", "postal", "region", "country", "ip", "action", "sku", "source", "lat", "lng"];
      exportSpreadsheet("ss_website_visitors_geo.xlsx", "Visitors Geo", headers, getVisitorRows());
    }});

    function getShopReviewShareUrl() {{
      const code = (document.getElementById("shopReviewCodeIn")?.value || shopReviewCode || "SSB843").trim();
      return `https://deepaksonids701-gif.github.io/ss-enterprises-belsand/?shop_visit=${{encodeURIComponent(code)}}`;
    }}

    function renderReviewsPanel() {{
      const body = document.getElementById("reviewsModBody");
      const inp = document.getElementById("shopReviewCodeIn");
      if (inp && !inp.value) inp.value = shopReviewCode;
      if (!body) return;
      if (!cloudReviews.length) {{
        body.innerHTML = `<tr><td colspan="8" style="color:var(--muted);">No customer product reviews yet. Customers can rate after Online Delivery or via your Showroom Visit Code.</td></tr>`;
        return;
      }}
      body.innerHTML = cloudReviews.map(r => {{
        const dt = r.createdAt && r.createdAt.seconds ? new Date(r.createdAt.seconds * 1000).toISOString().slice(0, 10) : "-";
        const verLabel = r.verificationType === "online_delivery"
          ? `<span class="badge ok">Online Delivery</span>`
          : `<span class="badge">Shop Visit (${{escQs(r.visitCode || "SSB843")}})</span>`;
        const visLabel = r.hidden ? `<span class="badge warn">Hidden</span>` : `<span class="badge ok">Visible</span>`;
        const toggleBtn = mode === "cloud"
          ? `<button type="button" class="btn btn-outline" style="padding:3px 7px;font-size:0.72rem;" onclick="toggleReviewHidden('${{escQs(r.id)}}', ${{!r.hidden}})">${{r.hidden ? "Unhide" : "Hide"}}</button>`
          : "";
        const delBtn = mode === "cloud" && activeRole === "owner"
          ? `<button type="button" class="btn btn-red" style="padding:3px 7px;font-size:0.72rem;margin-left:4px;" onclick="deleteReviewDoc('${{escQs(r.id)}}')">Del</button>`
          : "";
        return `<tr>
          <td>${{dt}}</td>
          <td><strong>${{escQs(r.itemName || r.sku)}}</strong><br><span style="font-size:0.72rem;color:var(--muted);">${{escQs(r.sku)}}</span></td>
          <td style="color:#f59e0b;font-weight:800;">${{"★".repeat(Number(r.rating || 5))}} (${{Number(r.rating || 5)}}/5)</td>
          <td>${{escQs(r.reviewerName || "-")}}<br><span style="font-size:0.72rem;color:var(--muted);">${{escQs(r.area || "")}}</span></td>
          <td>${{verLabel}}</td>
          <td style="max-width:240px;">${{escQs(r.comment || "-")}}</td>
          <td>${{visLabel}}</td>
          <td style="white-space:nowrap;">${{toggleBtn}}${{delBtn}}</td>
        </tr>`;
      }}).join("");
    }}

    window.toggleReviewHidden = async function(id, nextHidden) {{
      if (mode !== "cloud" || !id) return;
      try {{
        await updateDoc(doc(db, "product_reviews", id), {{ hidden: !!nextHidden, updatedAt: serverTimestamp() }});
      }} catch (err) {{
        alert("Review update failed: " + err.message);
      }}
    }};

    window.deleteReviewDoc = async function(id) {{
      if (mode !== "cloud" || activeRole !== "owner" || !id) return;
      if (!confirm("Delete this customer review permanently?")) return;
      try {{
        await deleteDoc(doc(db, "product_reviews", id));
      }} catch (err) {{
        alert("Delete failed: " + err.message);
      }}
    }};

    document.getElementById("saveShopReviewCodeBtn")?.addEventListener("click", async () => {{
      const msgEl = document.getElementById("shopReviewCodeMsg");
      const raw = (document.getElementById("shopReviewCodeIn")?.value || "").trim().slice(0, 20);
      if (raw.length < 4) {{
        if (msgEl) {{ msgEl.style.color = "#ef4444"; msgEl.textContent = "Code must be 4-20 characters."; }}
        return;
      }}
      shopReviewCode = raw;
      if (mode === "cloud") {{
        try {{
          await setDoc(doc(db, "settings", "review_gate"), {{ shopReviewCode: raw, updatedAt: serverTimestamp() }}, {{ merge: true }});
          if (msgEl) {{ msgEl.style.color = "#4ade80"; msgEl.textContent = `Live Showroom Review Code saved: ${{raw}}`; }}
        }} catch (err) {{
          if (msgEl) {{ msgEl.style.color = "#ef4444"; msgEl.textContent = "Save failed: " + err.message; }}
        }}
      }} else if (msgEl) {{
        msgEl.style.color = "#38bdf8";
        msgEl.textContent = `Demo Mode: Default live Showroom Code is SSB843 (sign in via Google Cloud Sync to customize to "${{raw}}").`;
      }}
    }});

    document.getElementById("copyShopReviewLinkBtn")?.addEventListener("click", async () => {{
      const url = getShopReviewShareUrl();
      const msgEl = document.getElementById("shopReviewCodeMsg");
      try {{
        await navigator.clipboard.writeText(url);
        if (msgEl) {{ msgEl.style.color = "#4ade80"; msgEl.textContent = "Copied Counter Review Link: " + url; }}
      }} catch (e) {{
        if (msgEl) msgEl.textContent = url;
      }}
    }});

    document.getElementById("shareShopReviewWaBtn")?.addEventListener("click", () => {{
      const url = getShopReviewShareUrl();
      const txt = `SS Enterprises Belsand me visit karne ke liye dhanyavaad! Aap hamare product ko yahan 1-click me rate & review kar sakte hain: ${{url}}`;
      window.open(`https://wa.me/?text=${{encodeURIComponent(txt)}}`, "_blank", "noopener");
    }});

    document.getElementById("exportReviewsBtn")?.addEventListener("click", () => {{
      const headers = ["sku", "itemName", "rating", "reviewerName", "area", "verificationType", "orderId", "visitCode", "comment", "hidden"];
      exportSpreadsheet("ss_customer_reviews.xlsx", "Customer Reviews", headers, cloudReviews || []);
    }});

    function compressCmsImageToDataUrl(file, maxW = 900, quality = 0.78) {{
      return new Promise((resolve, reject) => {{
        const reader = new FileReader();
        reader.onerror = () => reject(new Error("Could not read image file"));
        reader.onload = () => {{
          const img = new Image();
          img.onerror = () => reject(new Error("Invalid image format"));
          img.onload = () => {{
            const ratio = Math.min(1, maxW / img.width);
            const w = Math.max(1, Math.round(img.width * ratio));
            const h = Math.max(1, Math.round(img.height * ratio));
            const canvas = document.createElement("canvas");
            canvas.width = w;
            canvas.height = h;
            canvas.getContext("2d").drawImage(img, 0, 0, w, h);
            resolve(canvas.toDataURL("image/jpeg", quality));
          }};
          img.src = reader.result;
        }};
        reader.readAsDataURL(file);
      }});
    }}

    function bindCmsImageUpload(fileInputId, urlInputId, previewImgId, maxWidth) {{
      const fi = document.getElementById(fileInputId);
      if (!fi) return;
      fi.addEventListener("change", async (e) => {{
        const f = e.target.files && e.target.files[0];
        if (!f) return;
        try {{
          const dataUrl = await compressCmsImageToDataUrl(f, maxWidth, 0.78);
          const urlEl = document.getElementById(urlInputId);
          if (urlEl) urlEl.value = dataUrl;
          const pv = previewImgId ? document.getElementById(previewImgId) : null;
          if (pv) pv.src = dataUrl;
        }} catch (err) {{
          alert("Image upload failed: " + err.message);
        }} finally {{
          fi.value = "";
        }}
      }});
    }}
    bindCmsImageUpload("cfgUpiQrFile", "cfgUpiQrUrl", null, 480);
    bindCmsImageUpload("cfgBanner1File", "cfgBanner1Url", "pvBanner1Img", 920);
    bindCmsImageUpload("cfgBanner2File", "cfgBanner2Url", "pvBanner2Img", 920);

    function populateStorefrontCmsForms() {{
      const cfg = storefrontConfig || DEFAULT_STOREFRONT_CFG;
      const setVal = (id, v) => {{ const el = document.getElementById(id); if (el) el.value = v || ""; }};
      const setChk = (id, v) => {{ const el = document.getElementById(id); if (el) el.checked = v !== false; }};
      setVal("cfgBusinessName", cfg.business_name);
      setVal("cfgHours", cfg.hours);
      setVal("cfgHeroSubtext", cfg.heroSubtext);
      setVal("cfgAddress", cfg.address);
      setVal("cfgLandmark", cfg.landmark);
      setVal("cfgEmail", cfg.email);
      setVal("cfgWhatsapp", cfg.whatsapp);
      setVal("cfgGstin", cfg.gstin);
      setVal("cfgUpiId", cfg.upiId);
      setVal("cfgUpiQrUrl", cfg.upiQrUrl);
      setVal("cfgCopyrightText", cfg.copyrightText);
      setVal("cfgTopBarText", cfg.topBarText);
      setVal("cfgPromoText", cfg.promoText);
      setVal("cfgCoveredPins", Array.isArray(cfg.coveredPins) ? cfg.coveredPins.join(", ") : cfg.coveredPins);
      const b1 = (cfg.banners && cfg.banners.banner1) || DEFAULT_STOREFRONT_CFG.banners.banner1;
      const b2 = (cfg.banners && cfg.banners.banner2) || DEFAULT_STOREFRONT_CFG.banners.banner2;
      setVal("cfgBanner1Url", b1);
      setVal("cfgBanner2Url", b2);
      const pv1 = document.getElementById("pvBanner1Img");
      const pv2 = document.getElementById("pvBanner2Img");
      if (pv1) pv1.src = resolveOpsImg(b1);
      if (pv2) pv2.src = resolveOpsImg(b2);
      const tc = cfg.trustCards || {{}};
      [1, 2, 3, 4].forEach(n => {{
        setVal(`cfgTrust${{n}}T`, tc[`card${{n}}Title`] || "");
        setVal(`cfgTrust${{n}}S`, tc[`card${{n}}Sub`] || "");
      }});
      setVal("cfgGoogleShopUrl", cfg.googleShopUrl);
      setVal("cfgMapsUrl", cfg.googleMapsUrl);
      setVal("cfgJustdialUrl", cfg.justdialUrl);
      setVal("cfgFacebookUrl", cfg.facebookUrl);
      setVal("cfgInstagramUrl", cfg.instagramUrl);
      const vis = cfg.sectionVisibility || {{}};
      setChk("visTopBar", vis.topBar);
      setChk("visBanners", vis.banners);
      setChk("visAiAdvisor", vis.aiAdvisor);
      setChk("visTrustStrip", vis.trustStrip);
      setChk("visShowroomDesk", vis.showroomDesk);
      setChk("visShopPhotos", vis.shopPhotos);
      setChk("visStoreInfo", vis.storeInfo);
      setChk("visSiteFooter", vis.siteFooter);
    }}

    function showCmsBanner(bannerId, msg, kind = "ok") {{
      const el = document.getElementById(bannerId);
      if (!el) return;
      el.className = "status-banner " + kind;
      el.textContent = msg;
    }}

    function collectStorefrontCmsPayload() {{
      const g = (id) => (document.getElementById(id)?.value || "").trim();
      const c = (id) => !!document.getElementById(id)?.checked;
      return {{
        business_name: g("cfgBusinessName") || DEFAULT_STOREFRONT_CFG.business_name,
        address: g("cfgAddress"),
        landmark: g("cfgLandmark"),
        hours: g("cfgHours"),
        whatsapp: g("cfgWhatsapp"),
        phone: g("cfgWhatsapp"),
        email: g("cfgEmail"),
        gstin: g("cfgGstin"),
        upiId: g("cfgUpiId"),
        upiQrUrl: g("cfgUpiQrUrl"),
        topBarText: g("cfgTopBarText"),
        heroSubtext: g("cfgHeroSubtext"),
        promoText: g("cfgPromoText"),
        coveredPins: g("cfgCoveredPins"),
        googleShopUrl: g("cfgGoogleShopUrl"),
        googleMapsUrl: g("cfgMapsUrl"),
        justdialUrl: g("cfgJustdialUrl"),
        facebookUrl: g("cfgFacebookUrl"),
        instagramUrl: g("cfgInstagramUrl"),
        copyrightText: g("cfgCopyrightText"),
        banners: {{
          banner1: g("cfgBanner1Url") || DEFAULT_STOREFRONT_CFG.banners.banner1,
          banner2: g("cfgBanner2Url") || DEFAULT_STOREFRONT_CFG.banners.banner2
        }},
        trustCards: {{
          card1Title: g("cfgTrust1T"), card1Sub: g("cfgTrust1S"),
          card2Title: g("cfgTrust2T"), card2Sub: g("cfgTrust2S"),
          card3Title: g("cfgTrust3T"), card3Sub: g("cfgTrust3S"),
          card4Title: g("cfgTrust4T"), card4Sub: g("cfgTrust4S")
        }},
        sectionVisibility: {{
          topBar: c("visTopBar"),
          banners: c("visBanners"),
          aiAdvisor: c("visAiAdvisor"),
          trustStrip: c("visTrustStrip"),
          showroomDesk: c("visShowroomDesk"),
          shopPhotos: c("visShopPhotos"),
          storeInfo: c("visStoreInfo"),
          siteFooter: c("visSiteFooter")
        }}
      }};
    }}

    window.saveStorefrontConfig = async function(bannerId = "cmsStatusBannerProfile") {{
      if (activeRole !== "owner") return;
      const payload = collectStorefrontCmsPayload();
      storefrontConfig = payload;
      try {{ localStorage.setItem(STOREFRONT_CFG_KEY, JSON.stringify(payload)); }} catch (e) {{}}
      try {{
        if (mode === "cloud") {{
          await setDoc(doc(db, "settings", "storefront_config"), {{
            ...payload,
            updatedBy: currentUser?.email || currentUser?.uid || "owner",
            updatedAt: serverTimestamp()
          }});
          showCmsBanner(bannerId, "Published! Live Website updated for all visitors.", "ok");
        }} else {{
          showCmsBanner(bannerId, "Saved Locally! Open Storefront in this browser to preview, or Sign in via Google to publish for everyone.", "ok");
        }}
      }} catch (err) {{
        showCmsBanner(bannerId, "Publish failed: " + err.message, "err");
      }}
    }};

    window.resetStorefrontConfig = async function() {{
      if (activeRole !== "owner") return;
      if (!confirm("Reset Profile, Banners & Website Sections back to shop defaults?")) return;
      storefrontConfig = JSON.parse(JSON.stringify(DEFAULT_STOREFRONT_CFG));
      populateStorefrontCmsForms();
      try {{ localStorage.setItem(STOREFRONT_CFG_KEY, JSON.stringify(storefrontConfig)); }} catch (e) {{}}
      if (mode === "cloud") {{
        try {{
          await setDoc(doc(db, "settings", "storefront_config"), {{
            ...storefrontConfig,
            updatedBy: currentUser?.email || currentUser?.uid || "owner",
            updatedAt: serverTimestamp()
          }});
        }} catch (e) {{}}
      }}
      ["cmsStatusBannerProfile", "cmsStatusBannerVisuals", "cmsStatusBannerSections"].forEach(id =>
        showCmsBanner(id, "Reset to default shop profile & layout!", "info")
      );
    }};

    window.editDesc = async function(sku, val) {{
      if (activeRole !== "owner") return;
      const desc = String(val || "").trim().slice(0, 600);
      const item = state.items.find(x => x["Master SKU"] === sku);
      if (!item) return;
      item["Customer Description"] = desc;
      if (mode === "cloud") {{
        await setDoc(doc(db, "inventory", sku), {{
          sku,
          name: item["Item Name"] || sku,
          brand: item.Brand || "-",
          category: item.Category || "General",
          mrp: Number(item.MRP || 0),
          discountPct: Number(item["Discount %"] || 0),
          sellingPrice: Number(item["Selling Price"] || 0),
          stockQty: parseInt(item["Stock Qty"] || "0", 10),
          bufferQty: parseInt(item["Buffer Qty"] || String(BUFFER_MAX), 10),
          hsnCode: String(item["HSN Code"] || "0000"),
          gstPct: Number(item["GST %"] || 18),
          dataMode: ["DEMO", "LIVE", "ACTUAL"].includes(item["Data Mode"]) ? item["Data Mode"] : "LIVE",
          imageUrl: String(item.Image || ""),
          description: desc,
          deleted: false,
          updatedAt: serverTimestamp()
        }}, {{ merge: true }});
      }} else {{
        saveLocalState();
      }}
    }};

    window.deleteProduct = async function(sku, fromModal = false) {{
      if (activeRole !== "owner") return;
      const item = state.items.find(x => x["Master SKU"] === sku);
      const label = item ? `${{item["Item Name"]}} (${{sku}})` : sku;
      if (!confirm(`Delete product ${{label}} from Catalog and Live Website?`)) return;
      try {{
        if (mode === "cloud") {{
          const base = item || {{}};
          await setDoc(doc(db, "inventory", sku), {{
            sku,
            name: base["Item Name"] || sku,
            brand: base.Brand || "-",
            category: base.Category || "General",
            mrp: Number(base.MRP || 0),
            discountPct: Number(base["Discount %"] || 0),
            sellingPrice: Number(base["Selling Price"] || 0),
            stockQty: parseInt(base["Stock Qty"] || "0", 10),
            bufferQty: parseInt(base["Buffer Qty"] || String(BUFFER_MAX), 10),
            hsnCode: String(base["HSN Code"] || "0000"),
            gstPct: Number(base["GST %"] || 18),
            dataMode: ["DEMO", "LIVE", "ACTUAL"].includes(base["Data Mode"]) ? base["Data Mode"] : "LIVE",
            deleted: true,
            updatedAt: serverTimestamp()
          }}, {{ merge: true }});
        }} else {{
          state.deletedSkus = [...new Set([...(state.deletedSkus || []), sku])];
          state.items = state.items.filter(x => x["Master SKU"] !== sku);
          saveLocalState();
        }}
        showInvStatus(`Deleted ${{label}} from Catalog & Website.`, "ok");
        if (fromModal) renderQuickSearchResults(document.getElementById("modalSearchInput")?.value || "");
      }} catch (err) {{
        showInvStatus(`Delete failed: ${{err.message}}`, "err");
      }}
    }};

    window.runSdlcDiagnostics = async function() {{
      const el = document.getElementById("sdlcDiagResults");
      if (!el) return;
      const pricedCount = state.items.filter(x => Number(x["Selling Price"] || 0) > 0).length;
      const uniquePins = new Set([state.pins.owner, state.pins.manager, state.pins.staff]).size === 3;
      const swReg = ("serviceWorker" in navigator) ? !!(await navigator.serviceWorker.getRegistration().catch(() => null)) : false;
      const checks = [
        {{ name: "Catalog Loaded", ok: state.items.length > 0, info: `${{state.items.length}} active SKUs (${{pricedCount}} priced)` }},
        {{ name: "Deleted SKUs Tombstones", ok: true, info: `${{(state.deletedSkus || []).length}} hidden locally` }},
        {{ name: "Website CMS Config", ok: !!(storefrontConfig && storefrontConfig.business_name), info: storefrontConfig?.business_name || "Missing" }},
        {{ name: "Firebase App & Auth", ok: !!(fbApp && auth && db), info: mode === "cloud" ? `Cloud Live (${{currentUser?.email || "-"}})` : "Ready (Demo PIN mode active)" }},
        {{ name: "Unique 6-Digit Role PINs", ok: uniquePins, info: uniquePins ? "3 unique role PINs verified" : "Duplicate PIN detected" }},
        {{ name: "Offline PWA Service Worker", ok: swReg, info: swReg ? "Active" : "Pending registration / localhost" }}
      ];
      el.innerHTML = `<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:8px;">` +
        checks.map(c => `<div style="background:#fff;border:1px solid ${{c.ok ? "#86efac" : "#fde68a"}};border-radius:10px;padding:8px 10px;">
          <div style="font-weight:800;font-size:0.78rem;color:${{c.ok ? "#166534" : "#92400e"}};">${{c.ok ? "PASS" : "WARN"}} &bull; ${{escQs(c.name)}}</div>
          <div style="font-size:0.74rem;color:var(--muted);margin-top:2px;">${{escQs(c.info)}}</div>
        </div>`).join("") + `</div>`;
    }};

    function render() {{
      if (!activeRole) return;
      const isOwn = activeRole === "owner";
      const canMgr = isOwn || activeRole === "manager";
      document.getElementById("roleBadge").textContent = activeRole.toUpperCase() + " VIEW";
      refreshSyncBadge();
      document.getElementById("invRoleTag").textContent = activeRole.toUpperCase();
      document.getElementById("roleSubtitle").textContent =
        (mode === "cloud" ? `Cloud Live (${{currentUser.email}})` : "Local Offline Demo (This Device Only)") + "{wa_label}{gstin_label}";
      document.getElementById("teamTabBtn").style.display = isOwn ? "" : "none";
      document.getElementById("billTabBtn").style.display = canMgr ? "" : "none";
      document.getElementById("visitorsTabBtn").style.display = canMgr ? "" : "none";
      document.getElementById("reviewsTabBtn").style.display = canMgr ? "" : "none";
      document.getElementById("cmsNavGroup").style.display = isOwn ? "" : "none";
      document.getElementById("mobBillBtn").style.display = canMgr ? "" : "none";
      document.getElementById("mobVisitorsBtn").style.display = canMgr ? "" : "none";
      document.getElementById("mobReviewsBtn").style.display = canMgr ? "" : "none";
      document.getElementById("mobTeamBtn").style.display = isOwn ? "" : "none";
      document.getElementById("mobCmsProfileBtn").style.display = isOwn ? "" : "none";
      document.getElementById("mobCmsVisualsBtn").style.display = isOwn ? "" : "none";
      document.getElementById("mobCmsSectionsBtn").style.display = isOwn ? "" : "none";
      document.getElementById("cloudTeamBox").style.display = (mode === "cloud" && isOwn) ? "" : "none";
      document.getElementById("seedCloudBtn").style.display = (mode === "cloud" && isOwn) ? "" : "none";
      document.getElementById("syncLocalEditsBtn").style.display = (mode === "cloud" && isOwn && getLocalCustomItems().length > 0) ? "" : "none";
      document.getElementById("addProductForm").style.display = isOwn ? "grid" : "none";
      const impLbl = document.getElementById("importInvLabel");
      if (impLbl) impLbl.style.display = isOwn ? "inline-flex" : "none";
      document.getElementById("exportInvBtn").style.display = activeRole === "staff" ? "none" : "";
      document.getElementById("exportOrdersBtn").style.display = activeRole === "staff" ? "none" : "";
      document.getElementById("resetDemoBtn").style.display = (mode === "local" && isOwn) ? "" : "none";
      const invBanner = document.getElementById("invBanner");
      if (mode === "local" && isOwn && !invBanner.textContent) {{
        showInvStatus("Offline Demo PIN Mode: Photos & profile edits show in this browser. Sign Out & use Google Cloud Sync to publish to everyone!", "info");
      }}
      if (isOwn) {{
        document.getElementById("pinOwner").value = state.pins.owner;
        document.getElementById("pinManager").value = state.pins.manager;
        document.getElementById("pinStaff").value = state.pins.staff;
        populateStorefrontCmsForms();
      }}
      renderTabs();
      populateOrderDropdown();
      renderKpis();
      renderOrders();
      renderBillBook();
      renderInventory();
      renderReviewsPanel();
      renderAlerts();
      renderVisitors();
    }}
  </script>
</body>
</html>
"""


def main() -> int:
    rows = load_rows(CATALOG_CSV)
    profile = load_profile(CONFIG_JSON)
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build_app_html(rows, profile), encoding="utf-8")
    print(f"Ops PWA app generated: {OUT_HTML} ({len(rows)} products)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
