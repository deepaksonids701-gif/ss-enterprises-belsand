# SS Enterprises Belsand — Multi-Role PWA Management App

**Folder:** `08_management_app/`
**Cost:** Free (`₹0` — Progressive Web App with offline cache + CSV export)

## Role Permissions
| Capability | Owner | Manager | Staff |
| :--- | :---: | :---: | :---: |
| View Cost Price & Profit Margin | Yes | No | No |
| Edit MRP, Discount %, Selling Price | Yes | No | No |
| Stock In / Out & Low-Stock Alerts | Yes | Yes | View Only |
| Create Counter / WhatsApp Orders | Yes | Yes | Yes |
| Update Order / Installation Status | Yes | Yes | Yes |
| Export Inventory & Sales CSVs | Yes | Yes | No |

## How to Install on Laptop & Mobile Phones (Zero Cost)
1. Host `08_management_app/` alongside or on any free static host (Netlify Drop, GitHub Pages, or Firebase Hosting Spark Free Plan), OR run locally on the shop laptop (`python -m http.server 8766` inside `08_management_app/`).
2. **On Laptop (Chrome / Edge):** Open the app URL -> click the **Install** icon in the address bar -> launches as a desktop app window.
3. **On Staff / Manager / Owner Android Phones (Chrome):** Open the URL -> tap menu (`⋮`) -> **Install app / Add to Home screen**.
4. **Rebuild with latest CSV catalog anytime:**
   ```powershell
   python 05_automation/ops_app_builder.py
   ```

## Step 6 Upgrade Path (Multi-Device Cloud Sync)
- Connect **Firebase Spark Free Plan** (Firestore + Firebase Auth) for real-time login & multi-phone sync at `₹0/month`, OR sync exported CSVs directly with Google Sheets.
