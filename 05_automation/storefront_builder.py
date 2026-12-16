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

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  {f'<meta name="google-site-verification" content="{site_verif}" />' if site_verif else ''}
  <title>{shop_name} — Online Store & Catalog</title>
  <style>
    :root {{
      --bg: #f1f5f9; --card: #ffffff; --border: #e2e8f0;
      --text: #0f172a; --muted: #475569; --primary: #0284c7; --primary-dark: #0369a1;
      --green: #16a34a; --soft: #e0f2fe;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: system-ui, -apple-system, Segoe UI, sans-serif; background: var(--bg); color: var(--text); padding-bottom: 84px; }}
    .hero {{ background: linear-gradient(135deg, #090d16 0%, #0f172a 48%, #0369a1 100%); color: #fff; padding: 22px 16px; border-bottom: 3px solid #38bdf8; }}
    .wrap {{ max-width: 1140px; margin: 0 auto; }}
    .hero h1 {{ margin: 0 0 6px; font-size: 1.55rem; letter-spacing: -0.02em; }}
    .hero p {{ margin: 0 0 12px; color: #cbd5e1; font-size: 0.9rem; }}
    .pills {{ display: flex; flex-wrap: wrap; gap: 8px; font-size: 0.78rem; }}
    .pill {{ background: rgba(255,255,255,0.12); backdrop-filter: blur(6px); padding: 5px 11px; border-radius: 999px; border: 1px solid rgba(255,255,255,0.15); }}
    .main {{ padding: 16px; }}
    .cat-chips {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }}
    .chip {{ padding: 7px 13px; border-radius: 999px; border: 1px solid var(--border); background: var(--card); color: var(--text); font-size: 0.8rem; font-weight: 600; cursor: pointer; transition: all 0.18s; }}
    .chip:hover {{ border-color: var(--primary); color: var(--primary-dark); }}
    .chip.active {{ background: #0f172a; color: #fff; border-color: #0f172a; }}
    .controls {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }}
    input, select {{ padding: 10px 12px; border: 1px solid var(--border); border-radius: 10px; background: var(--card); font-size: 0.9rem; }}
    input[type="search"] {{ flex: 1; min-width: 220px; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(255px, 1fr)); gap: 14px; }}
    .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 13px; display: flex; flex-direction: column; gap: 8px; box-shadow: 0 2px 10px rgba(15,23,42,0.04); transition: transform 0.2s, box-shadow 0.2s, border-color 0.2s; }}
    .card:hover {{ transform: translateY(-2px); box-shadow: 0 10px 22px rgba(15,23,42,0.08); border-color: #94a3b8; }}
    .card.sku-focus {{ border: 2px solid #25D366; box-shadow: 0 0 0 4px rgba(37,211,102,0.22); }}
    .thumb-wrap {{ position: relative; width: 100%; aspect-ratio: 16 / 10; background: #f8fafc; border-radius: 10px; overflow: hidden; display: flex; align-items: center; justify-content: center; cursor: pointer; border: 1px solid #e2e8f0; }}
    .thumb-wrap img {{ width: 100%; height: 100%; object-fit: cover; display: block; transition: transform 0.25s; }}
    .card:hover .thumb-wrap img {{ transform: scale(1.03); }}
    .gal-badge {{ position: absolute; bottom: 7px; right: 7px; background: rgba(15,23,42,0.82); color: #fff; font-size: 0.72rem; font-weight: 700; padding: 3px 8px; border-radius: 999px; }}
    .meta-row {{ display: flex; justify-content: space-between; align-items: center; font-size: 0.75rem; color: var(--muted); gap: 6px; }}
    .brand-tag {{ background: var(--soft); color: var(--primary-dark); padding: 2px 8px; border-radius: 999px; font-weight: 600; }}
    .card h2 {{ margin: 0; font-size: 1rem; line-height: 1.3; }}
    .card p {{ margin: 0; font-size: 0.84rem; color: var(--muted); flex: 1; line-height: 1.45; }}
    .card-foot {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; padding-top: 8px; border-top: 1px solid var(--border); }}
    .price {{ font-weight: 700; color: var(--green); font-size: 0.96rem; }}
    .mrp {{ text-decoration: line-through; color: var(--muted); font-size: 0.78rem; margin-left: 5px; }}
    .disc-badge {{ background: #dcfce7; color: #166534; padding: 1px 6px; border-radius: 6px; font-size: 0.72rem; font-weight: 700; margin-left: 5px; }}
    .ask-badge {{ background: #fef3c7; color: #92400e; padding: 3px 8px; border-radius: 6px; font-size: 0.76rem; font-weight: 700; }}
    .btn {{ background: var(--primary); color: #fff; border: 0; border-radius: 8px; padding: 8px 12px; font-size: 0.84rem; font-weight: 600; cursor: pointer; }}
    .btn:hover {{ background: var(--primary-dark); }}
    .btn-outline {{ background: var(--card); color: var(--text); border: 1px solid var(--border); }}
    .cart-bar {{ position: fixed; bottom: 0; left: 0; right: 0; background: #0f172a; color: #fff; padding: 12px 16px; display: flex; justify-content: space-between; align-items: center; gap: 12px; z-index: 20; box-shadow: 0 -4px 18px rgba(15,23,42,0.18); }}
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
  </style>
</head>
<body>
  <header class="hero">
    <div class="wrap">
      <h1>{shop_name}</h1>
      <p>{address}</p>
      <div class="pills">
        <span class="pill">Prepaid Only (UPI / Online Payment)</span>
        <span class="pill">Brand Warranty</span>
        {f'<span class="pill">Hours: {hours_display}</span>' if hours_display else ''}
        <span class="pill">Service Areas: {areas}</span>
        {f'<a class="pill" style="color:#86efac;text-decoration:none;font-weight:600;" href="https://wa.me/{wa_digits}" target="_blank" rel="noopener">WhatsApp / Call: {wa_display}</a>' if wa_digits and wa_display else ''}
        <button type="button" class="pill" id="heroPayBtn" style="border:0;color:#fff;background:#16a34a;font-weight:700;cursor:pointer;">Pay UPI / WhatsApp Order</button>
        <button type="button" class="pill" id="custLoginOpenBtn" style="border:1px solid rgba(255,255,255,0.4);color:#fff;background:#0284c7;font-weight:700;cursor:pointer;">Customer Login &amp; Track Order</button>
        <button type="button" class="pill" id="dealerLoginOpenBtn" style="border:0;color:#0f172a;background:#fbbf24;font-weight:700;cursor:pointer;">Dealer / Manager Login</button>
        <a id="dealerOpsLinkPill" class="pill" href="./ops/" style="display:none;background:#38bdf8;color:#0f172a;text-decoration:none;font-weight:700;">Open Dealer Dashboard (Ops)</a>
        {f'<span class="pill">GSTIN: {gstin}</span>' if gstin else ''}
        {f'<a class="pill" style="color:#bae6fd;text-decoration:none;font-weight:600;" href="{maps_url}" target="_blank" rel="noopener">Shop Map Location</a>' if maps_url else ''}
        {f'<a class="pill" style="color:#fff;text-decoration:none;" href="{justdial}" target="_blank" rel="noopener">Justdial Listing</a>' if justdial else ''}
      </div>
    </div>
  </header>

  <main class="wrap main">
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:10px;margin-bottom:14px;">
      <img src="images/banner_ss_enterprises.jpg" alt="SS Enterprises Belsand Official Store Banner" style="width:100%;border-radius:12px;border:1px solid var(--border);object-fit:cover;max-height:175px;" />
      <img src="images/banner_dinesh_shop.jpg" alt="SS Enterprises DishTV &amp; Dinesh Pe Phone Counter" style="width:100%;border-radius:12px;border:1px solid var(--border);object-fit:cover;max-height:175px;" />
    </div>
    <div id="catChips" class="cat-chips"></div>
    <div class="controls">
      <input id="searchBox" type="search" placeholder="Search Sofa, Almirah, Cooler, TV, Inverter, Battery, CCTV..." />
      <select id="catFilter"><option value="">All Categories</option></select>
      <select id="brandFilter"><option value="">All Brands</option></select>
    </div>
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:10px;">
      <div id="countText" style="font-size:0.84rem;color:var(--muted);"></div>
      <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
        <span id="geoBadge" style="background:#e0f2fe;color:#0369a1;padding:4px 10px;border-radius:999px;font-size:0.78rem;font-weight:600;">Detecting delivery area...</span>
        <button type="button" id="gpsDetectBtn" class="btn btn-outline" style="padding:4px 10px;font-size:0.76rem;">Use Exact GPS</button>
      </div>
    </div>
    <div id="grid" class="grid"></div>
    <section style="margin-top:24px;background:var(--card);border:1px solid var(--border);border-radius:14px;padding:16px;">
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
  </main>

  <div class="cart-bar">
    <div class="wrap" style="width:100%;display:flex;justify-content:space-between;align-items:center;gap:12px;">
      <div>
        <strong id="cartCount">0 items</strong>
        <span id="cartTotal" style="margin-left:8px;color:#86efac;font-size:0.88rem;"></span>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <button class="btn" id="barWaBtn" style="background:#16a34a;">Order on WhatsApp</button>
        <button class="btn" id="openCartBtn">View Cart &amp; Pay</button>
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
        {f'<img src="{upi_qr}" alt="UPI QR Code" style="width:150px;height:150px;object-fit:contain;border-radius:8px;border:1px solid var(--border);background:#fff;margin:0 auto 6px;display:block;" />' if upi_qr else ''}
        <div style="font-size:0.84rem;margin-bottom:4px;">UPI ID: <strong>{upi_id}</strong> | <span id="upiPayTotal" style="color:#166534;font-weight:700;">Payable: Cart Total</span></div>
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
        <div style="display:flex;gap:8px;">
          <button class="btn" id="galWaBtn" type="button" style="background:#25D366;">Order / Ask on WhatsApp</button>
          <button class="btn" id="galAddBtn" type="button">+ Add to Cart</button>
        </div>
      </div>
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
          <h2 style="margin:0;font-size:1.12rem;">Customer Account &amp; Order Tracking</h2>
          <p style="margin:2px 0 0;font-size:0.78rem;color:var(--muted);">{shop_name} — Track live order &amp; delivery status</p>
        </div>
        <button class="btn btn-outline" id="closeCustModalBtn" type="button">Close</button>
      </div>
      <div id="custSignedOutBox">
        <button type="button" id="custGoogleBtn" class="btn" style="width:100%;margin-bottom:10px;">Sign in with Google to Track Orders</button>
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
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;padding:10px;background:#e0f2fe;border-radius:10px;margin-bottom:12px;">
          <div style="font-size:0.84rem;">Signed in: <strong id="custUserEmail">-</strong></div>
          <button type="button" id="custLogoutBtn" class="btn btn-outline" style="padding:5px 10px;font-size:0.78rem;">Sign Out</button>
        </div>
        <h3 style="margin:0 0 8px;font-size:0.96rem;">My Orders &amp; Live Status</h3>
        <div id="custOrdersList"></div>
      </div>
      <p id="custErr" style="color:#dc2626;font-size:0.8rem;margin:8px 0 0;min-height:16px;"></p>
    </div>
  </div>

  <script type="module">
    import {{ initializeApp }} from "https://www.gstatic.com/firebasejs/11.6.0/firebase-app.js";
    import {{ getFirestore, collection, doc, getDoc, setDoc, onSnapshot, addDoc, query, where, serverTimestamp }} from "https://www.gstatic.com/firebasejs/11.6.0/firebase-firestore.js";
    import {{ getAuth, signInWithPopup, signInWithRedirect, getRedirectResult, GoogleAuthProvider, signInWithEmailAndPassword, createUserWithEmailAndPassword, onAuthStateChanged, signOut }} from "https://www.gstatic.com/firebasejs/11.6.0/firebase-auth.js";

    const STATIC_ITEMS = {items_json};
    let ITEMS = STATIC_ITEMS.map(x => ({{ ...x }}));
    const WA_NUMBER = "{wa_digits}";
    const UPI_ID = "{upi_id}";
    const SHOP_NAME = "{shop_name}";
    const BOOTSTRAP_OWNER_EMAIL = "deepaksoni.ds701@gmail.com";
    const cart = {{}};
    let fbDb = null;
    let fbAuth = null;
    let currentAuthUser = null;
    let custUnsubs = [];
    let custOrdersUid = [];
    let custOrdersEmail = [];
    let visitorGeo = {{
      ip: "", city: "", region: "", country: "", postal: "",
      lat: null, lng: null, source: "ip-geo"
    }};

    function applyLocalPreviewFallback() {{
      try {{
        const raw = localStorage.getItem("ss_enterprises_ops_app_v2");
        if (!raw) return false;
        const parsed = JSON.parse(raw);
        if (!parsed || !Array.isArray(parsed.items) || !parsed.items.length) return false;
        const staticBySku = Object.fromEntries(STATIC_ITEMS.map(x => [x["Master SKU"], x]));
        ITEMS = parsed.items.map(v => {{
          const base = staticBySku[v["Master SKU"]] || {{}};
          return {{
            ...base,
            ...v,
            "Image": (v["Image"] && String(v["Image"]).trim()) ? v["Image"] : (base["Image"] || "")
          }};
        }});
        return true;
      }} catch (e) {{
        return false;
      }}
    }}

    if (applyLocalPreviewFallback()) {{
      // Reflected same-browser Ops App edits immediately until Cloud Firestore overrides
    }}

    window.addEventListener("storage", (ev) => {{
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
          return `<div class="order-card">
            <div style="display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;">
              <strong>${{o.item}} (x${{o.qty}})</strong>
              <strong>Rs. ${{o.amount || 0}}</strong>
            </div>
            <div style="font-size:0.76rem;color:var(--muted);margin-top:2px;">
              ${{o.trackingCode ? `Track ID: <strong>${{o.trackingCode}}</strong> • ` : ""}}${{o.date || ""}} • ${{o.pay || "UPI"}}${{o.payRef ? " (Ref: " + o.payRef + ")" : ""}}
            </div>
            <div style="margin-top:4px;font-size:0.8rem;">Status: <strong style="color:${{isCancelled ? "#dc2626" : "#0369a1"}};">${{st}}</strong></div>
            ${{stepsHtml}}
          </div>`;
        }}).join("");
      }}

      function startCustomerOrderSync(user) {{
        stopCustListeners();
        if (!user) return;
        custUnsubs.push(onSnapshot(
          query(collection(db, "orders"), where("customerUid", "==", user.uid)),
          (snap) => {{ custOrdersUid = snap.docs.map(d => ({{ id: d.id, ...d.data() }})); renderCustomerOrders(); }},
          () => {{}}
        ));
        if (user.email) {{
          custUnsubs.push(onSnapshot(
            query(collection(db, "orders"), where("customerEmail", "==", user.email.toLowerCase())),
            (snap) => {{ custOrdersEmail = snap.docs.map(d => ({{ id: d.id, ...d.data() }})); renderCustomerOrders(); }},
            () => {{}}
          ));
        }}
      }}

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
        const cartCustEl = document.getElementById("cartCustStatus");
        if (!user) {{
          stopCustListeners();
          if (openBtn) openBtn.textContent = "Dealer / Manager Login";
          if (opsPill) opsPill.style.display = "none";
          if (outBox) outBox.style.display = "";
          if (inBox) inBox.style.display = "none";
          if (custBtn) custBtn.textContent = "Customer Login & Track Order";
          if (custOut) custOut.style.display = "";
          if (custIn) custIn.style.display = "none";
          if (cartCustEl) cartCustEl.textContent = "Tip: Log in via 'Customer Login' above to track your order status live!";
          renderCustomerOrders();
          return;
        }}
        if (custBtn) custBtn.textContent = "My Orders (Track)";
        if (custOut) custOut.style.display = "none";
        if (custIn) custIn.style.display = "block";
        if (custEmailEl) custEmailEl.textContent = user.email || user.uid;
        if (cartCustEl) cartCustEl.textContent = `Logged in as ${{user.email || user.displayName}} — order saves automatically to My Orders!`;
        const nameIn = document.getElementById("custName");
        if (nameIn && !nameIn.value.trim() && user.displayName) nameIn.value = user.displayName;
        startCustomerOrderSync(user);

        try {{
          const roleRef = doc(db, "roles", user.uid);
          let roleSnap = await getDoc(roleRef);
          if (!roleSnap.exists() && user.email === BOOTSTRAP_OWNER_EMAIL && user.emailVerified) {{
            await setDoc(roleRef, {{ role: "owner", email: user.email, name: (user.displayName || "Owner").slice(0, 100) }});
            roleSnap = await getDoc(roleRef);
          }}
          if (!roleSnap.exists()) {{
            if (openBtn) openBtn.textContent = "Dealer / Manager Login";
            if (opsPill) opsPill.style.display = "none";
            if (outBox) outBox.style.display = "";
            if (inBox) inBox.style.display = "none";
            if (errEl) errEl.textContent = "Currently signed in as Customer (" + (user.email || user.uid) + "). Only Owner-approved accounts in Team & PINs can open Ops Dashboard.";
            return;
          }}
          const roleName = String(roleSnap.data().role || "staff").toUpperCase();
          if (openBtn) openBtn.textContent = `Logged in: ${{roleName}}`;
          if (opsPill) opsPill.style.display = "inline-block";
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
            "Customer Description": base["Customer Description"] || `${{v.brand || ""}} ${{v.category || ""}} — Brand Warranty & Prepaid UPI`.trim(),
            "MRP": v.mrp ?? base["MRP"] ?? 0,
            "Discount %": v.discountPct ?? base["Discount %"] ?? 0,
            "Selling Price": v.sellingPrice ?? base["Selling Price"] ?? 0,
            "Stock Qty": v.stockQty ?? base["Stock Qty"] ?? 0,
            "Image": (v.imageUrl && v.imageUrl.trim()) ? v.imageUrl : (base["Image"] || "")
          }};
        }});
        ITEMS = Object.values(bySku).sort((a, b) => a["Master SKU"].localeCompare(b["Master SKU"]));
        refreshFilters();
        renderGrid();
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

    function renderCatChips() {{
      const wrap = document.getElementById("catChips");
      if (!wrap) return;
      const activeCat = catFilter.value;
      const counts = {{}};
      ITEMS.forEach(i => {{ counts[i.Category] = (counts[i.Category] || 0) + 1; }});
      const cats = ["", ...Object.keys(counts)];
      wrap.innerHTML = cats.map(c => `
        <button type="button" class="chip ${{activeCat === c ? "active" : ""}}" onclick="selectCatChip('${{c.replace(/'/g, "\\'")}}')">
          ${{c ? c : "All Products"}} (${{c ? counts[c] : ITEMS.length}})
        </button>
      `).join("");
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
      if (p <= 0) return `<span class="ask-badge">Ask Rate on WhatsApp</span>`;
      const mrpHtml = mrp > p ? `<span class="mrp">Rs. ${{mrp}}</span>` : "";
      const discHtml = disc > 0 ? `<span class="disc-badge">${{disc}}% OFF</span>` : "";
      return `<div><span class="price">Rs. ${{p}}</span>${{mrpHtml}}${{discHtml}}</div>`;
    }}

    function formatPrice(item) {{
      const p = Number(item["Selling Price"] || 0);
      return p > 0 ? `Rs. ${{p}}` : "Price Blank (Ask Rate on WhatsApp)";
    }}

    const urlSku = new URLSearchParams(location.search).get("sku") || "";

    function renderGrid() {{
      renderCatChips();
      const q = searchBox.value.trim().toLowerCase();
      const cat = catFilter.value;
      const brand = brandFilter.value;
      const filtered = ITEMS.filter(i =>
        (!cat || i.Category === cat) &&
        (!brand || i.Brand === brand) &&
        (!q || (i["Item Name"] + " " + i.Brand + " " + i.Category + " " + i["Master SKU"] + " " + i["Customer Description"]).toLowerCase().includes(q))
      );
      document.getElementById("countText").textContent = `Showing ${{filtered.length}} of ${{ITEMS.length}} products`;
      grid.innerHTML = filtered.map(i => {{
        const sku = i["Master SKU"];
        const qty = cart[sku] || 0;
        const gal = getGalleryList(i);
        const imgHtml = gal.length
          ? `<div class="thumb-wrap" onclick="openGallery('${{sku}}')"><img src="${{gal[0]}}" alt="${{i["Item Name"]}}" loading="lazy" />${{gal.length > 1 ? `<span class="gal-badge">+${{gal.length}} Photos</span>` : ""}}</div>`
          : "";
        const waIconSvg = `<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.33.16 11.9c0 2.1.55 4.15 1.6 5.95L0 24l6.33-1.66a11.86 11.86 0 0 0 5.73 1.46h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.42zM12.07 21.8h-.01a9.9 9.9 0 0 1-5.05-1.38l-.36-.22-3.76.99 1-3.66-.24-.38a9.87 9.87 0 0 1-1.51-5.25c0-5.46 4.44-9.9 9.91-9.9 2.64 0 5.13 1.03 7 2.9a9.84 9.84 0 0 1 2.9 7c0 5.46-4.44 9.9-9.88 9.9zm5.43-7.42c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.17-.17.2-.35.22-.65.07-.3-.15-1.26-.46-2.4-1.48-.89-.79-1.48-1.77-1.66-2.07-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.02-.52-.08-.15-.67-1.62-.92-2.22-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.22 3.08.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.22 1.36.19 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.3.17-1.42-.07-.12-.27-.2-.57-.35z"/></svg>`;
        return `<article class="card ${{urlSku === sku ? "sku-focus" : ""}}" id="card-${{sku}}">
          ${{imgHtml}}
          <div class="meta-row"><span>${{sku}}</span><span class="brand-tag">${{i.Brand}}</span></div>
          <h2>${{i["Item Name"]}}</h2>
          <p>${{i["Customer Description"]}}</p>
          <div class="card-foot">
            ${{formatPriceHtml(i)}}
            <div style="display:flex;gap:6px;align-items:center;">
              <button class="btn" title="Chat &amp; Order this item on WhatsApp" style="padding:7px 9px;font-size:0.78rem;background:#25D366;color:#fff;display:inline-flex;align-items:center;gap:4px;" onclick="quickWaOrder('${{sku}}')">${{waIconSvg}}<span>Ask</span></button>
              <button class="btn" onclick="addToCart('${{sku}}')">${{qty ? `Added (${{qty}})` : "+ Add"}}</button>
            </div>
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
      document.getElementById("galWaBtn").onclick = () => quickWaOrder(sku);
      document.getElementById("galAddBtn").onclick = () => {{ addToCart(sku); document.getElementById("galleryModal").classList.remove("open"); }};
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

    document.getElementById("heroPayBtn").addEventListener("click", () => {{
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

    document.getElementById("custLoginOpenBtn").addEventListener("click", () => {{
      document.getElementById("customerModal").classList.add("open");
    }});
    document.getElementById("closeCustModalBtn").addEventListener("click", () => {{
      document.getElementById("customerModal").classList.remove("open");
    }});
    document.getElementById("custGoogleBtn").addEventListener("click", async () => {{
      const errEl = document.getElementById("custErr");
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

    document.getElementById("dealerLoginOpenBtn").addEventListener("click", () => {{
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
    renderGrid();
    updateCartBar();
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
