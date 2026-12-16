# Firebase Real-Time Sync Plan (Zero-Cost Spark Tier) — SS Enterprises Belsand

**Environment Verified:**
- Node.js: `v24.21.0`
- Firebase CLI: `15.40.0`
- Authenticated Account: `deepaksoni.ds701@gmail.com`

---

## 1. Zero-Cost Architecture Evaluation (Spark Plan = ₹0/month)
To keep monthly cost strictly **`₹0`** while adding real-time multi-device sync across Laptop + Owner/Manager/Staff mobile phones:

- **Hosting stays on GitHub Pages (`₹0`):** Keeps `docs/` images (`108.5 KB` total) and static PWA assets off Firebase Storage/Hosting bandwidth.
- **Cloud Firestore (Spark Free Tier):**
  - Free daily quota: **50,000 reads / 20,000 writes / 20,000 deletes per day**, **1 GiB storage** — more than enough for a single shop's 35–200 products, daily counter/WhatsApp orders, and CRM updates.
  - **Bandwidth-saving rule:** Store only text/JSON records (`items`, `orders`, `customers`, `roles`) in Firestore; keep product images on GitHub Pages (`docs/images/`).
  - **Read-optimization:** Use real-time `onSnapshot` listeners on `orders` (latest/open orders) and `inventory` (compact catalog collection), avoiding unnecessary re-fetches.
- **Firebase Authentication (Spark Free Tier — ₹0):**
  - **Recommended:** **Google Sign-In** or **Email/Password** for `Owner`, `Manager`, and `Staff` accounts (`₹0` unlimited free, zero SMS gateway fees).
  - *Avoid paid SMS OTP blasts* (Spark Phone Auth is capped at 10 SMS/day).
- **Security Rules (`firestore.rules`):**
  - Must be authored via `firestore-rules-author` enforcing role-based access (`roles/{uid}` mapping each user to `owner`, `manager`, or `staff`):
    - `owner`: full read/write on `inventory` (including `costPrice`), `orders`, `roles`, and `config`.
    - `manager`: read/write `stockQty` and `orders` (no access to `costPrice` / `roles`).
    - `staff`: read `inventory` public fields (`sellingPrice`, `mrp`, `stockQty`), create `orders`, update delivery/installation `status` only.

---

## 2. Step-by-Step Integration Roadmap
1. **Select or Create Firebase Project:** Choose an existing Firebase Project ID or create a new project (e.g., `ss-enterprises-belsand`) on the Spark (free) plan.
2. **Provision Firestore & Web App Config:** Create Firestore database, register a Web App (`apps:create WEB`), and retrieve `firebaseConfig` via CLI.
3. **Configure Firebase Auth:** Enable Google Sign-In / Email-Password and add `deepaksonids701-gif.github.io` + `localhost` to Authorized Domains.
4. **Author & Deploy Security Rules:** Delegate `firestore.rules` creation to `firestore-rules-author` for strict Owner/Manager/Staff enforcement, then deploy rules (`deploy --only firestore:rules`).
5. **Wire Ops App (`08_management_app/`) & Seed Data:** Connect Firestore real-time `onSnapshot` + Firebase Auth sign-in into `ops_app_builder.py`, seed the 35 products, rebuild `docs/`, and push to GitHub Pages.
