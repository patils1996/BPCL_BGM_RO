# BPCL Belgaum Territory - Dealer Portal & Contact Directory

An interactive, user-friendly contact management and infrastructure locator application built for the Bharat Petroleum Belgaum Territory, Karnataka State Office.

The application is built directly from `Contact details belgaum dealers.xlsx` and includes all **410 Retail Outlets** across 5 Sales Areas and 5 Districts.

---

## 🚀 How to Run the Application

### Option 1: One-Click Desktop Launcher (Recommended)
Simply **double-click** `run_app.bat` in this folder:
- Automatically starts the local server.
- Launches the web dashboard in your default browser at `http://127.0.0.1:5000`.
- Supports live re-reading of `Contact details belgaum dealers.xlsx` and custom Excel exports.

### Option 2: Standalone Offline Edition (Zero Installation)
Simply **double-click** `dealer_directory.html`:
- Opens immediately in Google Chrome, Microsoft Edge, Mozilla Firefox, or any modern browser.
- **Zero server / Python required**.
- All 410 dealer records, coordinates, and contact details are pre-embedded.
- You can freely copy this single HTML file to any computer, email it to colleagues, or share via USB.

---

## 🌟 Key Application Features

1. **Instant Search & Multi-Criteria Filtering**:
   - Real-time global search across Dealer Name, ROID (e.g. `258183`), Address, District, Sales Officer, and Mobile number.
   - Filter dropdowns by **Sales Area** (Desur Retail, Haveri Retail, Bagalkot-retail, Dharwad Retail, Desur 2 Retail).
   - Filter dropdowns by **District** (Belgaum / Belagavi, Dharwad, Bagalkot, Haveri, Gadag).
   - Filter dropdowns by **Sales Officer** (Vinit Atmaram Sakhare, Muthukumar M, Spandan J Patkar, Saigiridhar K, Jaydip Chauhan).
   - Quick-toggle chips for **24x7 Stations**, **Pure for Sure (PFS)**, **EV Charging**, **Restrooms**, **Air/Nitrogen**, and **UPI/Smart Fleet**.

2. **Multiple View Modes**:
   - **📇 Dealer Cards Grid**: Modern responsive cards with outlet status, sales area tag, fuel prices, and quick action buttons.
   - **📋 Contact Table / Phonebook**: Compact, sortable desk view optimized for rapid telephone lookups and office use.
   - **🗺️ Interactive Territory Map**: Leaflet.js map plotting all 410 dealer GPS coordinates with color-coded pins and click-to-navigate popups.

3. **One-Click Communication & Actions**:
   - 📞 **Direct Call**: One click triggers the dealer's 10-digit mobile number (`tel:` protocol).
   - 💬 **WhatsApp**: Opens WhatsApp directly pre-filled with an official polite greeting.
   - 🗺️ **Google Maps Navigation**: Navigates directly to the outlet's exact GPS coordinates.
   - 📋 **Copy Details**: Formats the dealer's full profile to the clipboard for rapid sharing over WhatsApp or Email.

4. **Full 88-Parameter Dealer Profile Modal**:
   - Click the info button on any dealer to view operational hours, prevailing fuel prices (EBMS/HSD/Speed), complete amenities checklist, Sales Officer phone & email, and official BPCL web locator page.

5. **Data Export & Print**:
   - **Excel & CSV Export**: Download filtered dealer lists directly.
   - **Print Directory**: Clean, formatted print layout for a physical phonebook or PDF save.

6. **Live Data Sync**:
   - If `Contact details belgaum dealers.xlsx` is modified or replaced, simply click **"Sync Excel"** in the top bar (or run `python data_processor.py`) to update the app instantly.

---

## 📁 File Structure

- `run_app.bat`: Windows desktop launcher script.
- `dealer_directory.html`: Standalone portable offline application.
- `app.py`: Flask web server with REST APIs and export endpoints.
- `data_processor.py`: Data normalization, cleaning, and caching engine.
- `dealers_data.json`: Structured, high-speed cached dataset (410 records).
- `templates/index.html`: Web dashboard interface template.
- `Contact details belgaum dealers.xlsx`: Source dataset.
