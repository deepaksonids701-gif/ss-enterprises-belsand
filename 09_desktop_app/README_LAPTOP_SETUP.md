# SS Enterprises Belsand — Laptop / Windows Desktop Software Setup

All three surfaces share the **exact same live Cloud Firestore database (`ss-enterprises-belsand`)** in real time:
- **Customer Storefront:** https://deepaksonids701-gif.github.io/ss-enterprises-belsand/
- **Mobile Ops App (PWA):** https://deepaksonids701-gif.github.io/ss-enterprises-belsand/ops/
- **Laptop / Windows Desktop App:** Launches the same live Ops App in standalone window mode (`--app=`) with zero browser clutter.

## Option 1 — 1-Click Chrome / Edge Desktop App Install (Recommended for Customer Laptop)
1. Open Google Chrome or Microsoft Edge on the customer's Windows laptop and visit:
   `https://deepaksonids701-gif.github.io/ss-enterprises-belsand/ops/`
2. Click the **Install** icon in the address bar (or `Menu ⋮ -> Apps / Cast, save, and share -> Install SS Enterprises Belsand — Ops App`).
3. It installs as a standalone Windows Desktop app in the Start Menu & Desktop and auto-updates whenever new features are pushed.

## Option 2 — Ready Launcher Files in This Folder
- Double-click **`SS_Enterprises_Ops_Desktop.bat`** to open the Ops Admin Console directly in standalone app-window mode.
- Double-click **`SS_Enterprises_Storefront_Desktop.bat`** to open the Storefront preview in standalone window mode.
- Right-click **`Create_Desktop_Shortcut.ps1` -> Run with PowerShell** to create a `SS Enterprises Ops Console` shortcut on the Windows Desktop.

## Handover & Ownership Transfer Checklist (When With Customer)
1. **Ops App & Storefront Admin:** Sign in with Google as Owner -> Open **Team & Role PINs** -> add customer's Gmail account (`owner` role) or invite in Firebase Console.
2. **Firebase Spark Plan (₹0/mo):** Firebase Console -> Project `ss-enterprises-belsand` -> Project Settings -> **Users and permissions** -> Add customer's Gmail as **Owner** (customer accepts the email invite).
3. **Google Business Profile & GitHub (if transferring code repo):** Add customer's Gmail as Primary Owner in GBP (7-day Google cooldown before removing helper), and use GitHub Settings -> Danger Zone -> Transfer ownership if moving the repo.
