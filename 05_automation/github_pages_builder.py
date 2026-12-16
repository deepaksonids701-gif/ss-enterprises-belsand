"""GitHub Pages Bundle Builder for SS Enterprises Belsand.

Builds a clean, zero-cost, mobile-optimized static deployment folder at docs/:
- docs/index.html              (Storefront Website + optimized images/)
- docs/ops/                    (Multi-Role PWA Ops App for Mobile & Laptop Install)
- docs/whatsapp/               (WhatsApp Business Catalog Design & Copy Helper)
- docs/gbp/                    (Google Business Profile Copy-Paste Kit)
- docs/checklist/index.html    (Interactive Setup Checklist)
- docs/.nojekyll               (Bypass Jekyll processing on GitHub Pages)
"""

import csv
import shutil
from pathlib import Path
from PIL import Image

from ops_app_builder import main as build_ops_app
from storefront_builder import main as build_storefront
from whatsapp_design_builder import build_whatsapp_html, load_profile, load_rows


BASE_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = BASE_DIR / "docs"
STOREFRONT_DIR = BASE_DIR / "04_website_and_seo" / "storefront"
OPS_DIR = BASE_DIR / "08_management_app"
CHECKLIST_SRC = BASE_DIR / "checklist.html"


def copy_optimized_images(src_dir: Path, dst_dir: Path) -> tuple[int, int]:
    """Copy and web-compress JPG/PNG images to keep mobile bandwidth minimal."""
    dst_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    total_bytes = 0
    if not src_dir.exists():
        return 0, 0
    for img_path in src_dir.iterdir():
        if not img_path.is_file():
            continue
        ext = img_path.suffix.lower()
        target = dst_dir / img_path.name
        if ext in {".jpg", ".jpeg"}:
            with Image.open(img_path) as im:
                im = im.convert("RGB")
                im.thumbnail((720, 480))
                im.save(target, format="JPEG", quality=78, optimize=True)
        elif ext in {".png", ".webp"}:
            shutil.copy2(img_path, target)
        else:
            continue
        count += 1
        total_bytes += target.stat().st_size
    return count, total_bytes


def build_merchant_feed(rows: list[dict], profile: dict, out_path: Path) -> int:
    """Write a Google Merchant Center TSV feed for priced, image-backed products."""
    base_url = (profile.get("contact", {}).get("website_url") or "https://deepaksonids701-gif.github.io/ss-enterprises-belsand/").strip()
    if not base_url.endswith("/"):
        base_url += "/"
    headers = [
        "id", "title", "description", "link", "image_link",
        "additional_image_link", "availability", "price", "brand",
        "condition", "identifier_exists", "product_type",
    ]
    def clean(val: str) -> str:
        return " ".join(str(val or "").replace("\t", " ").split())

    feed_rows = []
    for r in rows:
        sku = clean(r.get("Master SKU", ""))
        img = clean(r.get("Image", ""))
        try:
            price = float(str(r.get("Selling Price") or "").strip() or 0)
        except ValueError:
            price = 0.0
        if not sku or not img or price <= 0:
            continue
        try:
            qty = int(float(str(r.get("Stock Qty") or "0").strip() or 0))
        except ValueError:
            qty = 0
        gal = [clean(x) for x in str(r.get("Gallery") or "").split("|") if clean(x) and clean(x) != img][:10]
        extra_imgs = ",".join(base_url + g.lstrip("/") for g in gal)
        brand = clean(r.get("Brand") or "SS Enterprises")
        if brand.lower() in {"generic / oem", "multi-brand", ""}:
            brand = "SS Enterprises Belsand"
        feed_rows.append([
            sku,
            clean(r.get("Item Name", ""))[:150],
            clean(r.get("Customer Description") or r.get("Item Name", ""))[:4900],
            f"{base_url}?sku={sku}",
            base_url + img.lstrip("/"),
            extra_imgs,
            "in_stock" if qty > 0 else "out_of_stock",
            f"{price:.2f} INR",
            brand[:70],
            "new",
            "false",
            clean(r.get("Category") or "Electronics"),
        ])

    with out_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(headers)
        writer.writerows(feed_rows)
    return len(feed_rows)


def main() -> int:
    # Ensure latest storefront and ops app HTML are built from CSV/config first
    build_storefront()
    build_ops_app()

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    (DOCS_DIR / ".nojekyll").write_text("", encoding="utf-8")

    # 1. Storefront -> docs/
    shutil.copy2(STOREFRONT_DIR / "index.html", DOCS_DIR / "index.html")
    img_count, img_bytes = copy_optimized_images(STOREFRONT_DIR / "images", DOCS_DIR / "images")

    # 2. Multi-Role PWA Ops App -> docs/ops/
    ops_dst = DOCS_DIR / "ops"
    ops_dst.mkdir(parents=True, exist_ok=True)
    for fname in ("index.html", "manifest.webmanifest", "sw.js", "icon-192.png", "icon-512.png"):
        src = OPS_DIR / fname
        if src.exists():
            shutil.copy2(src, ops_dst / fname)

    # 3. WhatsApp Catalog Design -> docs/whatsapp/index.html
    wa_dst = DOCS_DIR / "whatsapp"
    wa_dst.mkdir(parents=True, exist_ok=True)
    wa_rows = load_rows(BASE_DIR / "01_inventory" / "catalog_details.csv")
    wa_prof = load_profile(BASE_DIR / "config" / "business_profile.json")
    (wa_dst / "index.html").write_text(
        build_whatsapp_html(wa_rows, wa_prof, image_prefix="../images/"),
        encoding="utf-8",
    )

    # 4. Google Business Profile Kit -> docs/gbp/index.html
    gbp_src = BASE_DIR / "04_website_and_seo" / "gbp_kit.html"
    if gbp_src.exists():
        gbp_dst = DOCS_DIR / "gbp"
        gbp_dst.mkdir(parents=True, exist_ok=True)
        shutil.copy2(gbp_src, gbp_dst / "index.html")

    # 5. Interactive Checklist -> docs/checklist/index.html
    if CHECKLIST_SRC.exists():
        chk_dst = DOCS_DIR / "checklist"
        chk_dst.mkdir(parents=True, exist_ok=True)
        shutil.copy2(CHECKLIST_SRC, chk_dst / "index.html")

    # 6. Dedicated Dealer / Manager Login Route -> docs/login/index.html
    login_dst = DOCS_DIR / "login"
    login_dst.mkdir(parents=True, exist_ok=True)
    (login_dst / "index.html").write_text(
        '<!DOCTYPE html><html><head><meta charset="UTF-8"><meta http-equiv="refresh" content="0;url=../?login=1"><title>Dealer Login — SS Enterprises Belsand</title></head><body><script>location.replace("../?login=1");</script><p>Redirecting to <a href="../?login=1">Dealer Login</a>...</p></body></html>\n',
        encoding="utf-8",
    )

    # 7. Google Merchant Center TSV Product Feed -> docs/merchant_feed.tsv
    feed_count = build_merchant_feed(wa_rows, wa_prof, DOCS_DIR / "merchant_feed.tsv")

    print(f"GitHub Pages bundle built at: {DOCS_DIR}")
    print(f"Optimized images: {img_count} file(s), total {img_bytes / 1024:.1f} KB")
    print(f"Merchant Center TSV feed: {feed_count} priced items -> {DOCS_DIR / 'merchant_feed.tsv'}")
    print("URLs once published on GitHub Pages:")
    print("  Storefront: https://<username>.github.io/<repo>/")
    print("  Mobile Ops PWA: https://<username>.github.io/<repo>/ops/")
    print("  WhatsApp Design: https://<username>.github.io/<repo>/whatsapp/")
    print("  GBP Setup Kit: https://<username>.github.io/<repo>/gbp/")
    print("  Checklist: https://<username>.github.io/<repo>/checklist/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
