# SS Enterprises Belsand — Owner Handover & System Directory

## 1. Account Ownership & Access
- **GitHub Repository & Live Website Owner:** `deepaksonids701-gif` (`https://github.com/deepaksonids701-gif/ss-enterprises-belsand`)
- **Firebase Cloud Database & Auth Owner:** `deepaksoni.ds701@gmail.com` (Project: `ss-enterprises-belsand`, Region: `asia-south1`)
- **Offline Demo PINs (Local Device Testing Only):**
  - Owner: `112233` | Manager: `223344` | Staff: `334455`
  - Note: Use **Sign in with Google (`deepaksoni.ds701@gmail.com`)** for live multi-device Cloud Sync, and create Staff/Manager cloud logins from the **Team & PINs** tab inside the Ops App.

## 2. Live Public & Management URLs (Zero-Cost GitHub Pages)
- **Customer Storefront Website:** https://deepaksonids701-gif.github.io/ss-enterprises-belsand/
- **Ops Management PWA (Owner / Manager / Staff):** https://deepaksonids701-gif.github.io/ss-enterprises-belsand/ops/
- **WhatsApp Catalog Copy Helper:** https://deepaksonids701-gif.github.io/ss-enterprises-belsand/whatsapp/
- **Google Business Profile Kit:** https://deepaksonids701-gif.github.io/ss-enterprises-belsand/gbp/
- **Setup Checklist Tracker:** https://deepaksonids701-gif.github.io/ss-enterprises-belsand/checklist/

## 3. Core Workspace Files & Automation Tools
- **Business Configuration:** `config/business_profile.json`
- **Master Product Catalog (56 Products + Multi-Photo `Gallery` Column):** `01_inventory/catalog_details.csv`
- **Pricing Calculator & Margin Report:** `05_automation/pricing_calculator.py` -> `06_reports/pricing_summary.md`
- **Storefront Generator:** `05_automation/storefront_builder.py`
- **Ops PWA Generator (Orders, Online/Offline Channels, 2-Part Split Pay, GST Bill Book PDF, Visitors Geo-IP Logs):** `05_automation/ops_app_builder.py`
- **Full Site & GitHub Pages Bundle Builder:** `05_automation/github_pages_builder.py`
- **Firestore Security Rules:** `firestore.rules`

## 4. Product Photos & Pricing Maintenance
- **Multi-Photo Galleries:** Grouped product images live in `04_website_and_seo/storefront/images/` and are mapped via the `Gallery` column (`|`-separated paths) in `01_inventory/catalog_details.csv`.
- **Blank-Price Items:** Products added without rates display `"Ask Rate on WhatsApp"` on the storefront and `"Blank (Ask Rate)"` in the Ops App until you update `MRP` and `Discount %` in either the Ops App or `01_inventory/catalog_details.csv`.
- **Rebuild Command:** Run `python 05_automation/github_pages_builder.py` then push `docs/` to `main`.
