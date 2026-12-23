"""Visual WhatsApp Business Catalog Design & Copy Helper for SS Enterprises Belsand.

Reads 01_inventory/catalog_details.csv and config/business_profile.json and
generates 02_whatsapp/catalog_design.html (also published to docs/whatsapp/index.html)
showing the WhatsApp Business profile mockup, 4 Collections, 35 item cards with
1-tap copy buttons, Quick Replies, and CRM labels.
"""

import csv
import html
import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
CATALOG_CSV = BASE_DIR / "01_inventory" / "catalog_details.csv"
CONFIG_JSON = BASE_DIR / "config" / "business_profile.json"
OUT_HTML = BASE_DIR / "02_whatsapp" / "catalog_design.html"


def load_rows(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def load_profile(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def build_whatsapp_html(rows: list[dict], profile: dict, image_prefix: str = "../images/") -> str:
    shop_name = html.escape(profile.get("business_name", "SS Enterprises Belsand"))
    loc = profile.get("location", {})
    address = html.escape(loc.get("full_address", "Belsand, Sitamarhi - 843316"))
    wa = html.escape(profile.get("contact", {}).get("whatsapp_number", "+919931084367"))
    site = html.escape(profile.get("contact", {}).get("website_url", ""))
    gstin = html.escape(profile.get("tax_and_payments", {}).get("gstin", ""))

    # Normalize image path relative to /whatsapp/ or 02_whatsapp/
    normalized_rows = []
    for r in rows:
        item = dict(r)
        img_name = Path(item.get("Image") or "").name
        item["ResolvedImg"] = f"{image_prefix}{img_name}" if img_name else ""
        normalized_rows.append(item)

    items_json = json.dumps(normalized_rows, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <link rel="icon" type="image/x-icon" href="../favicon.ico" />
  <link rel="icon" type="image/png" sizes="192x192" href="../icon-192.png" />
  <title>{shop_name} — WhatsApp Catalog Design</title>
  <style>
    :root {{
      --wa-green: #075e54; --wa-accent: #25d366; --bg: #efeae2;
      --card: #ffffff; --border: #e2e8f0; --text: #111b21; --muted: #54656f;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: system-ui, -apple-system, Segoe UI, sans-serif; background: var(--bg); color: var(--text); padding-bottom: 48px; }}
    .wa-header {{ background: var(--wa-green); color: #fff; padding: 18px 16px; }}
    .wrap {{ max-width: 960px; margin: 0 auto; }}
    .wa-header h1 {{ margin: 0 0 4px; font-size: 1.3rem; }}
    .wa-header p {{ margin: 0; font-size: 0.85rem; color: #d1fae5; }}
    .main {{ padding: 14px 16px; display: flex; flex-direction: column; gap: 16px; }}
    .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 14px 16px; }}
    .card h2 {{ margin: 0 0 8px; font-size: 1.02rem; color: var(--wa-green); }}
    .kv {{ font-size: 0.86rem; line-height: 1.6; overflow-wrap: anywhere; word-break: break-word; }}
    .jump-bar {{ display: flex; flex-wrap: nowrap; gap: 6px; overflow-x: auto; scrollbar-width: none; margin-top: 10px; }}
    .jump-pill {{ background: rgba(255,255,255,0.16); color: #fff; text-decoration: none; font-size: 0.76rem; font-weight: 600; padding: 5px 11px; border-radius: 999px; white-space: nowrap; border: 1px solid rgba(255,255,255,0.22); }}
    .tabs {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    .tab {{ padding: 7px 12px; border-radius: 999px; border: 1px solid #cbd5e1; background: #fff; font-size: 0.8rem; font-weight: 600; cursor: pointer; white-space: nowrap; flex: 0 0 auto; }}
    .tab.active {{ background: var(--wa-green); color: #fff; border-color: var(--wa-green); }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(265px, 1fr)); gap: 12px; }}
    .item {{ background: #fff; border: 1px solid var(--border); border-radius: 12px; overflow: hidden; display: flex; flex-direction: column; }}
    .thumb {{ width: 100%; aspect-ratio: 16 / 10; object-fit: cover; background: #f1f5f9; display: block; }}
    .item-body {{ padding: 12px; display: flex; flex-direction: column; gap: 6px; flex: 1; }}
    .sku {{ font-size: 0.74rem; color: var(--muted); }}
    .title {{ font-weight: 700; font-size: 0.96rem; }}
    .price {{ color: #15803d; font-weight: 700; font-size: 0.9rem; }}
    .desc {{ font-size: 0.82rem; color: var(--muted); flex: 1; overflow-wrap: anywhere; }}
    .copy-row {{ display: flex; flex-wrap: wrap; gap: 6px; padding-top: 8px; border-top: 1px solid var(--border); align-items: center; }}
    .rate-in {{ flex: 1 1 130px; min-width: 120px; padding: 7px 9px; border: 1px solid #94a3b8; border-radius: 7px; font-size: 0.8rem; }}
    .btn {{ padding: 7px 11px; border-radius: 7px; border: 1px solid #cbd5e1; background: #f8fafc; font-size: 0.78rem; font-weight: 600; cursor: pointer; text-decoration: none; color: var(--text); display: inline-block; white-space: nowrap; flex-shrink: 0; }}
    .btn:hover {{ background: #dcfce7; border-color: #16a34a; }}
    .btn-wa {{ background: #16a34a; color: #fff; border-color: #16a34a; }}
    .btn-wa:hover {{ background: #15803d; color: #fff; }}
    .reply-box {{ background: #dcf8c6; border-radius: 10px; padding: 10px 12px; font-size: 0.84rem; margin-bottom: 8px; display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; }}
    .reply-box > div {{ min-width: 0; flex: 1; overflow-wrap: anywhere; word-break: break-word; }}
    @media (max-width: 640px) {{
      .main {{ padding: 12px; gap: 12px; }}
      .card {{ padding: 12px; }}
      .tabs {{ flex-wrap: nowrap; overflow-x: auto; -webkit-overflow-scrolling: touch; scrollbar-width: none; padding-bottom: 4px; }}
      .tabs::-webkit-scrollbar, .jump-bar::-webkit-scrollbar {{ display: none; }}
      .grid {{ grid-template-columns: 1fr; }}
    }}
    .toast {{ position: fixed; bottom: 18px; right: 18px; background: var(--wa-green); color: #fff; padding: 9px 14px; border-radius: 8px; font-size: 0.84rem; opacity: 0; transition: opacity 0.2s; pointer-events: none; }}
    .toast.show {{ opacity: 1; }}
  </style>
</head>
<body>
  <header class="wa-header">
    <div class="wrap">
      <h1>{shop_name} — WhatsApp Business Catalog Design</h1>
      <p>WhatsApp: {wa} • GSTIN: {gstin} • 4 Collections • {len(rows)} Items</p>
      <div class="jump-bar">
        <a class="jump-pill" href="#secProfile">1. Profile</a>
        <a class="jump-pill" href="#secCatalog">2. Catalog ({len(rows)})</a>
        <a class="jump-pill" href="#secReplies">3. Greeting &amp; Quick Replies</a>
      </div>
    </div>
  </header>

  <main class="wrap main">
    <section class="card" id="secProfile">
      <h2>1. WhatsApp Business Profile Setup (Copy-Paste)</h2>
      <div class="kv">
        <div><strong>Business Name:</strong> {shop_name}</div>
        <div><strong>Category:</strong> Electronics / Security &amp; Surveillance / Home Appliances</div>
        <div><strong>Address:</strong> {address}</div>
        <div><strong>Website:</strong> {site}</div>
        <div><strong>CRM Labels:</strong> New Order, Site Survey / Installation, Installation Scheduled, Out for Delivery, Paid, Pending</div>
      </div>
    </section>

    <section class="card" id="secCatalog">
      <h2>2. Catalog Collections (All Categories • {len(rows)} Products)</h2>
      <p style="font-size:0.82rem;color:var(--muted);margin:0 0 8px;">Dealer Guide: Type any item's <strong>Original Rate (Rs.)</strong> below (or sync from Ops App), click <strong>Save Photo</strong> to download image to phone gallery, then copy Name / Price / Description into WhatsApp Business Catalog.</p>
      <div class="tabs" id="colTabs" style="margin:10px 0 12px;"></div>
      <div class="grid" id="itemsGrid"></div>
    </section>

    <section class="card" id="secReplies">
      <h2>3. Greeting &amp; Quick Replies (1-Tap Copy)</h2>
      <div id="repliesRoot"></div>
    </section>
  </main>

  <div class="toast" id="toast">Copied!</div>

  <script type="module">
    import {{ initializeApp }} from "https://www.gstatic.com/firebasejs/11.6.0/firebase-app.js";
    import {{ getFirestore, collection, onSnapshot }} from "https://www.gstatic.com/firebasejs/11.6.0/firebase-firestore.js";

    const STATIC_ITEMS = {items_json};
    let ITEMS = STATIC_ITEMS.map(x => ({{ ...x }}));
    const IMAGE_PREFIX = {json.dumps(image_prefix)};
    const WA_RATE_KEY = "ss_enterprises_wa_custom_rates_v1";
    let customRates = {{}};
    try {{ customRates = JSON.parse(localStorage.getItem(WA_RATE_KEY) || "{{}}"); }} catch (e) {{}}

    function resolveImg(raw) {{
      const s = String(raw || "").trim();
      if (!s) return "";
      if (s.startsWith("data:") || s.startsWith("http") || s.startsWith("../")) return s;
      const fname = s.split("/").pop();
      return fname ? IMAGE_PREFIX + fname : "";
    }}

    try {{
      const rawOps = localStorage.getItem("ss_enterprises_ops_app_v2");
      if (rawOps) {{
        const parsed = JSON.parse(rawOps);
        if (parsed && Array.isArray(parsed.items)) {{
          const opsMap = Object.fromEntries(parsed.items.map(v => [v["Master SKU"], v]));
          ITEMS = ITEMS.map(x => {{
            const o = opsMap[x["Master SKU"]];
            return o ? {{ ...x, ...o, ResolvedImg: resolveImg(o["Image"] || x["Image"]) }} : x;
          }});
        }}
      }}
    }} catch (e) {{}}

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
      onSnapshot(collection(db, "inventory"), (snap) => {{
        if (snap.empty) return;
        const bySku = Object.fromEntries(STATIC_ITEMS.map(x => [x["Master SKU"], {{ ...x }}]));
        snap.docs.forEach(d => {{
          const v = d.data();
          const b = bySku[v.sku] || {{}};
          const rawImg = (v.imageUrl && v.imageUrl.trim()) ? v.imageUrl : (b["Image"] || "");
          bySku[v.sku] = {{
            ...b,
            "Master SKU": v.sku,
            "Item Name": v.name || b["Item Name"] || v.sku,
            "Brand": v.brand || b["Brand"] || "",
            "Category": v.category || b["Category"] || "Home Appliances & Power Backup",
            "WhatsApp Collection": b["WhatsApp Collection"] || v.category || "Collection 4 — Power Backup & Home Appliances",
            "Customer Description": b["Customer Description"] || `${{v.brand || ""}} ${{v.category || ""}} — Brand Warranty & Prepaid UPI.`.trim(),
            "MRP": v.mrp ?? b["MRP"] ?? "",
            "Discount %": v.discountPct ?? b["Discount %"] ?? "",
            "Selling Price": v.sellingPrice ?? b["Selling Price"] ?? "",
            "Image": rawImg,
            "ResolvedImg": resolveImg(rawImg)
          }};
        }});
        ITEMS = Object.values(bySku).sort((a, b) => a["Master SKU"].localeCompare(b["Master SKU"]));
        renderTabs();
        renderItems();
      }}, () => {{}});
    }} catch (e) {{}}
    const REPLIES = [
      {{
        code: "Greeting",
        text: "नमस्ते! SS Enterprises Belsand में आपका स्वागत है। हमारे यहाँ CP Plus CCTV कैमरा सेटअप, Okaya/Exide/Luminous इन्वर्टर-बैटरी, Wi-Fi राउटर्स, Smart Home डिवाइसेस, LED TV और Dish TV DTH असली ब्रांड वारंटी व Prepaid (UPI/Online) पेमेंट सुविधा के साथ उपलब्ध हैं। कैटलॉग देखें: {site}"
      }},
      {{
        code: "/cctv",
        text: "अपने घर और दुकान को रखें 24x7 सुरक्षित! हमारे पास असली CP Plus HD और Wi-Fi CCTV (2/4/8 कैमरा कॉम्बो) मोबाइल लाइव व्यू और प्रोफेशनल इंस्टॉलेशन के साथ उपलब्ध हैं। बुकिंग के लिए लोकेशन भेजें।"
      }},
      {{
        code: "/battery",
        text: "SS Enterprises Belsand पर Okaya, Exide और Luminous के असली इन्वर्टर और ट्यूबलर बैटरी कॉम्बो ब्रांड वारंटी व स्थानीय डिलीवरी (Prepaid UPI/Online) के साथ उपलब्ध हैं। कृपया अपने घर/दुकान का लोड बताएं!"
      }},
      {{
        code: "/wifi",
        text: "हमारे पास Dual-Band Wi-Fi Routers, Mesh Systems, 4G/5G SIM Routers और Range Extenders आसान सेटअप के साथ उपलब्ध हैं। कृपया बताएं कि आपको घर के लिए चाहिए या दुकान/ऑफिस के लिए?"
      }},
      {{
        code: "/pay",
        text: "हमारा स्टोर केवल Prepaid ऑर्डर स्वीकार करता है — UPI या ऑनलाइन पेमेंट के बाद ही ऑर्डर कन्फर्म और डिस्पैच/इंस्टॉल किया जाता है। सभी प्रोडक्ट्स असली ब्रांड वारंटी के साथ आते हैं।"
      }},
      {{
        code: "/feedback",
        text: "नमस्ते! उम्मीद है SS Enterprises Belsand से लिया गया प्रोडक्ट/इंस्टॉलेशन बढ़िया काम कर रहा है। कृपया हमारा नंबर सेव कर लें ताकि नए स्टॉक और ऑफर्स की जानकारी आपको मिलती रहे!"
      }}
    ];

    const cols = ["All", ...new Set(ITEMS.map(i => i["WhatsApp Collection"]))];
    let activeCol = "All";

    function toast(msg) {{
      const t = document.getElementById("toast");
      t.textContent = msg;
      t.classList.add("show");
      setTimeout(() => t.classList.remove("show"), 1500);
    }}

    window.copyText = async function(text, label) {{
      await navigator.clipboard.writeText(text);
      toast(`${{label}} copied!`);
    }};

    function renderTabs() {{
      document.getElementById("colTabs").innerHTML = cols.map(c =>
        `<button class="tab ${{c === activeCol ? "active" : ""}}" onclick="setCol('${{c.replace(/'/g, "\\\\'")}}')">${{c === "All" ? `All (${{ITEMS.length}})` : c.split("(")[0].trim()}}</button>`
      ).join("");
    }}

    window.setCol = function(col) {{
      activeCol = col;
      renderTabs();
      renderItems();
    }};

    function getEffectivePrice(item) {{
      const sku = item["Master SKU"];
      if (customRates[sku] !== undefined && String(customRates[sku]).trim() !== "") {{
        return String(customRates[sku]).trim();
      }}
      const p = Number(item["Selling Price"] || 0);
      return p > 0 ? String(p) : "";
    }}

    window.setWaRate = function(sku, val) {{
      customRates[sku] = val;
      try {{ localStorage.setItem(WA_RATE_KEY, JSON.stringify(customRates)); }} catch (e) {{}}
      renderItems();
    }};

    function renderItems() {{
      const list = activeCol === "All" ? ITEMS : ITEMS.filter(i => i["WhatsApp Collection"] === activeCol);
      document.getElementById("itemsGrid").innerHTML = list.map((i) => {{
        const sku = i["Master SKU"];
        const effPrice = getEffectivePrice(i);
        const mrpNum = Number(i.MRP || 0);
        const discNum = Number(i["Discount %"] || 0);
        const priceDisplay = effPrice
          ? `Rs. ${{effPrice}}${{mrpNum > Number(effPrice) ? ` <span style="text-decoration:line-through;color:#64748b;font-weight:400;font-size:0.8rem;">Rs. ${{mrpNum}}</span>` : ""}}`
          : `<span style="color:#92400e;">Blank Rate — Enter Dealer Price Below</span>`;
        const mrpPart = mrpNum > 0 ? ` | MRP Rs. ${{mrpNum}}${{discNum > 0 ? " (" + discNum + "% OFF)" : ""}}` : "";
        const pricePart = effPrice ? ` | Best Price: Rs. ${{effPrice}}` : "";
        const desc = `${{i["Customer Description"]}} Brand: ${{i.Brand}}${{mrpPart}}${{pricePart}} | SKU: ${{sku}} | Brand Warranty | Prepaid Order (UPI / Online).`;
        const imgUrl = i.ResolvedImg || resolveImg(i.Image);
        return `<article class="item">
          ${{imgUrl ? `<img class="thumb" src="${{imgUrl}}" alt="${{i["Item Name"]}}" loading="lazy" />` : ""}}
          <div class="item-body">
            <div class="sku">${{sku}} • ${{i.Brand}}</div>
            <div class="title">${{i["Item Name"]}}</div>
            <div class="price">${{priceDisplay}}</div>
            <div class="desc">${{desc}}</div>
            <div style="display:flex;gap:6px;align-items:center;margin-top:4px;">
              <input class="rate-in" type="number" min="0" placeholder="Original Rate Rs." value="${{effPrice}}" onchange="setWaRate('${{sku}}', this.value)" />
              ${{imgUrl ? `<a class="btn" href="${{imgUrl}}" download="${{sku}}.jpg">Save Photo</a>` : ""}}
            </div>
            <div class="copy-row">
              <button class="btn" onclick='copyText(${{JSON.stringify(i["Item Name"])}}, "Name")'>Copy Name</button>
              <button class="btn btn-wa" onclick='copyText(${{JSON.stringify(effPrice || "0")}}, "Price")'>Copy Price</button>
              <button class="btn" onclick='copyText(${{JSON.stringify(desc)}}, "Description")'>Copy Desc</button>
            </div>
          </div>
        </article>`;
      }}).join("");
    }}

    function renderReplies() {{
      document.getElementById("repliesRoot").innerHTML = REPLIES.map(r => `
        <div class="reply-box">
          <div><strong>${{r.code}}:</strong> ${{r.text}}</div>
          <button class="btn" style="flex-shrink:0;" onclick='copyText(${{JSON.stringify(r.text)}}, "${{r.code}}")'>Copy</button>
        </div>
      `).join("");
    }}

    renderTabs();
    renderItems();
    renderReplies();
  </script>
</body>
</html>
"""


def main(image_prefix: str = "../04_website_and_seo/storefront/images/") -> int:
    rows = load_rows(CATALOG_CSV)
    profile = load_profile(CONFIG_JSON)
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build_whatsapp_html(rows, profile, image_prefix=image_prefix), encoding="utf-8")
    print(f"WhatsApp catalog design generated: {OUT_HTML} ({len(rows)} items)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
