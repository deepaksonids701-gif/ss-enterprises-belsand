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
  <title>{shop_name} — Online Store & Catalog</title>
  <style>
    :root {{
      --bg: #f8fafc; --card: #ffffff; --border: #e2e8f0;
      --text: #0f172a; --muted: #475569; --primary: #0284c7; --primary-dark: #0369a1;
      --green: #16a34a; --soft: #e0f2fe;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: system-ui, -apple-system, Segoe UI, sans-serif; background: var(--bg); color: var(--text); padding-bottom: 84px; }}
    .hero {{ background: linear-gradient(135deg, #0f172a, #1e3a5f); color: #fff; padding: 20px 16px; }}
    .wrap {{ max-width: 1100px; margin: 0 auto; }}
    .hero h1 {{ margin: 0 0 6px; font-size: 1.5rem; }}
    .hero p {{ margin: 0 0 10px; color: #cbd5e1; font-size: 0.9rem; }}
    .pills {{ display: flex; flex-wrap: wrap; gap: 8px; font-size: 0.78rem; }}
    .pill {{ background: rgba(255,255,255,0.12); padding: 4px 10px; border-radius: 999px; }}
    .main {{ padding: 16px; }}
    .controls {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }}
    input, select {{ padding: 10px 12px; border: 1px solid var(--border); border-radius: 10px; background: var(--card); font-size: 0.9rem; }}
    input[type="search"] {{ flex: 1; min-width: 220px; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 12px; }}
    .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 14px; display: flex; flex-direction: column; gap: 8px; }}
    .thumb-wrap {{ width: 100%; aspect-ratio: 16 / 10; background: #f1f5f9; border-radius: 8px; overflow: hidden; display: flex; align-items: center; justify-content: center; }}
    .thumb-wrap img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
    .meta-row {{ display: flex; justify-content: space-between; font-size: 0.76rem; color: var(--muted); }}
    .brand-tag {{ background: var(--soft); color: var(--primary-dark); padding: 2px 8px; border-radius: 999px; font-weight: 600; }}
    .card h2 {{ margin: 0; font-size: 1rem; }}
    .card p {{ margin: 0; font-size: 0.85rem; color: var(--muted); flex: 1; }}
    .card-foot {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; padding-top: 8px; border-top: 1px solid var(--border); }}
    .price {{ font-weight: 700; color: var(--green); font-size: 0.96rem; }}
    .mrp {{ text-decoration: line-through; color: var(--muted); font-size: 0.78rem; margin-left: 5px; }}
    .disc-badge {{ background: #dcfce7; color: #166534; padding: 1px 6px; border-radius: 6px; font-size: 0.72rem; font-weight: 700; margin-left: 5px; }}
    .btn {{ background: var(--primary); color: #fff; border: 0; border-radius: 8px; padding: 8px 12px; font-size: 0.84rem; font-weight: 600; cursor: pointer; }}
    .btn:hover {{ background: var(--primary-dark); }}
    .btn-outline {{ background: var(--card); color: var(--text); border: 1px solid var(--border); }}
    .cart-bar {{ position: fixed; bottom: 0; left: 0; right: 0; background: #0f172a; color: #fff; padding: 12px 16px; display: flex; justify-content: space-between; align-items: center; gap: 12px; z-index: 20; }}
    .modal-bg {{ position: fixed; inset: 0; background: rgba(15,23,42,0.65); display: none; align-items: center; justify-content: center; padding: 14px; z-index: 40; }}
    .modal-bg.open {{ display: flex; }}
    .modal {{ background: var(--card); border-radius: 14px; max-width: 540px; width: 100%; max-height: 88vh; overflow-y: auto; padding: 18px; space-y: 10px; }}
    .cart-item {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 8px 0; border-bottom: 1px solid var(--border); font-size: 0.88rem; }}
    .qty-ctrl {{ display: flex; align-items: center; gap: 6px; }}
    .qty-ctrl button {{ width: 26px; height: 26px; border: 1px solid var(--border); background: var(--bg); border-radius: 6px; cursor: pointer; }}
    .field {{ width: 100%; margin-top: 8px; }}
    .actions {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }}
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
        {f'<span class="pill">GSTIN: {gstin}</span>' if gstin else ''}
        {f'<a class="pill" style="color:#fff;text-decoration:none;" href="{justdial}" target="_blank" rel="noopener">Justdial Listing</a>' if justdial else ''}
      </div>
    </div>
  </header>

  <main class="wrap main">
    <div class="controls">
      <input id="searchBox" type="search" placeholder="Search CP Plus, Okaya, Exide, Luminous, Dish TV, LED TV, Wi-Fi..." />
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
      <input id="custName" class="field" type="text" placeholder="Your Name" />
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

  <script type="module">
    import {{ initializeApp }} from "https://www.gstatic.com/firebasejs/11.6.0/firebase-app.js";
    import {{ getFirestore, collection, onSnapshot, addDoc, serverTimestamp }} from "https://www.gstatic.com/firebasejs/11.6.0/firebase-firestore.js";

    const STATIC_ITEMS = {items_json};
    let ITEMS = STATIC_ITEMS.map(x => ({{ ...x }}));
    const WA_NUMBER = "{wa_digits}";
    const UPI_ID = "{upi_id}";
    const SHOP_NAME = "{shop_name}";
    const cart = {{}};
    let fbDb = null;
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

    function formatPriceHtml(item) {{
      const p = Number(item["Selling Price"] || 0);
      const mrp = Number(item["MRP"] || 0);
      const disc = Number(item["Discount %"] || 0);
      if (p <= 0) return `<span class="price">Prepaid Rate (Ask)</span>`;
      const mrpHtml = mrp > p ? `<span class="mrp">Rs. ${{mrp}}</span>` : "";
      const discHtml = disc > 0 ? `<span class="disc-badge">${{disc}}% OFF</span>` : "";
      return `<div><span class="price">Rs. ${{p}}</span>${{mrpHtml}}${{discHtml}}</div>`;
    }}

    function formatPrice(item) {{
      const p = Number(item["Selling Price"] || 0);
      return p > 0 ? `Rs. ${{p}}` : "Best Rate (Quote on WhatsApp)";
    }}

    function renderGrid() {{
      const q = searchBox.value.trim().toLowerCase();
      const cat = catFilter.value;
      const brand = brandFilter.value;
      const filtered = ITEMS.filter(i =>
        (!cat || i.Category === cat) &&
        (!brand || i.Brand === brand) &&
        (!q || (i["Item Name"] + " " + i.Brand + " " + i["Master SKU"] + " " + i["Customer Description"]).toLowerCase().includes(q))
      );
      document.getElementById("countText").textContent = `Showing ${{filtered.length}} of ${{ITEMS.length}} products`;
      grid.innerHTML = filtered.map(i => {{
        const qty = cart[i["Master SKU"]] || 0;
        const imgHtml = i.Image
          ? `<div class="thumb-wrap"><img src="${{i.Image}}" alt="${{i["Item Name"]}}" loading="lazy" /></div>`
          : "";
        const waIconSvg = `<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.33.16 11.9c0 2.1.55 4.15 1.6 5.95L0 24l6.33-1.66a11.86 11.86 0 0 0 5.73 1.46h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.42zM12.07 21.8h-.01a9.9 9.9 0 0 1-5.05-1.38l-.36-.22-3.76.99 1-3.66-.24-.38a9.87 9.87 0 0 1-1.51-5.25c0-5.46 4.44-9.9 9.91-9.9 2.64 0 5.13 1.03 7 2.9a9.84 9.84 0 0 1 2.9 7c0 5.46-4.44 9.9-9.88 9.9zm5.43-7.42c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.17-.17.2-.35.22-.65.07-.3-.15-1.26-.46-2.4-1.48-.89-.79-1.48-1.77-1.66-2.07-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.02-.52-.08-.15-.67-1.62-.92-2.22-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.22 3.08.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.22 1.36.19 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.3.17-1.42-.07-.12-.27-.2-.57-.35z"/></svg>`;
        return `<article class="card">
          ${{imgHtml}}
          <div class="meta-row"><span>${{i["Master SKU"]}}</span><span class="brand-tag">${{i.Brand}}</span></div>
          <h2>${{i["Item Name"]}}</h2>
          <p>${{i["Customer Description"]}}</p>
          <div class="card-foot">
            ${{formatPriceHtml(i)}}
            <div style="display:flex;gap:6px;align-items:center;">
              <button class="btn" title="Chat &amp; Order this item on WhatsApp" style="padding:7px 9px;font-size:0.78rem;background:#25D366;color:#fff;display:inline-flex;align-items:center;gap:4px;" onclick="quickWaOrder('${{i["Master SKU"]}}')">${{waIconSvg}}<span>Ask</span></button>
              <button class="btn" onclick="addToCart('${{i["Master SKU"]}}')">${{qty ? `Added (${{qty}})` : "+ Add"}}</button>
            </div>
          </div>
        </article>`;
      }}).join("");
    }}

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
      syncVisitorGeo("whatsapp_enquiry", sku);
      const msg = [
        `Hello ${{SHOP_NAME}}, I am enquiring from your website about this product:`,
        `Product: ${{item["Item Name"]}}`,
        `Brand: ${{item.Brand || "-"}} | Category: ${{item.Category || "-"}}`,
        `SKU: ${{sku}}`,
        `Website Price: ${{priceStr}}${{mrp > 0 ? " (MRP: Rs. " + mrp + ")" : ""}}`,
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
    const waPayShareBtn = document.getElementById("waPayShareBtn");
    if (waPayShareBtn) {{
      waPayShareBtn.addEventListener("click", () => {{
        openWhatsAppMsg(buildOrderMessage(true));
      }});
    }}
    document.getElementById("waOrderBtn").addEventListener("click", () => {{
      const msg = buildOrderMessage(false);
      if (!msg) {{ document.getElementById("orderHint").textContent = "Please add at least one product first."; return; }}
      openWhatsAppMsg(msg);
    }});
    document.getElementById("copyOrderBtn").addEventListener("click", async () => {{
      const msg = buildOrderMessage();
      if (!msg) {{ document.getElementById("orderHint").textContent = "Please add at least one product first."; return; }}
      await navigator.clipboard.writeText(msg);
      document.getElementById("orderHint").textContent = "Order summary copied!";
    }});

    searchBox.addEventListener("input", renderGrid);
    catFilter.addEventListener("change", renderGrid);
    brandFilter.addEventListener("change", renderGrid);
    renderGrid();
    updateCartBar();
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
