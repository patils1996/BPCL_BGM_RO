"""
Generates the standalone, zero-dependency, double-clickable 'dealer_directory.html'
file with embedded dealers dataset for offline & portable usage.
"""

import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, 'dealers_data.json')
TEMPLATE_PATH = os.path.join(BASE_DIR, 'templates', 'index.html')
OUTPUT_PATH = os.path.join(BASE_DIR, 'dealer_directory.html')

with open(JSON_PATH, 'r', encoding='utf-8') as f:
    dealers_json = f.read()

with open(TEMPLATE_PATH, 'r', encoding='utf-8') as f:
    html_content = f.read()

# Replace the fetch call with the embedded dataset
replacement_js = f"""
    // Embedded dealers dataset (410 records)
    const EMBEDDED_DEALERS = {dealers_json};

    async function fetchDealersData() {{
      allDealers = EMBEDDED_DEALERS;
      document.getElementById('totalCount').textContent = allDealers.length;
      applyFilters();
    }}
"""

# Replace fetchDealersData in the template
old_fetch = """    // Fetch dealers data from Flask API
    async function fetchDealersData() {
      try {
        const res = await fetch('/api/dealers');
        const data = await res.json();
        allDealers = data.dealers || [];
        document.getElementById('totalCount').textContent = allDealers.length;
        applyFilters();
      } catch (e) {
        console.error('Error fetching dealers:', e);
      }
    }"""

# Also replace exportData with client-side CSV export
client_export_js = """    // Client-side export functionality for standalone mode
    function exportData(format) {
      if (format === 'xlsx') {
        alert('For Excel (.xlsx) formatting with custom styles, run the application with run_app.bat.\\n\\nDownloading as standard CSV (compatible with Excel)...');
      }
      
      const headers = ['ROID', 'RO Name', 'Dealer Phone', 'Sales Area', 'District', 'Address', 'Pincode', 'Sales Officer', 'Sales Officer Phone', 'Sales Officer Email', '24x7', 'Pure for Sure', 'EV Charging', 'Restroom', 'Digital/Nitrogen Air', 'Products', 'Prices', 'Latitude', 'Longitude'];
      
      const rows = currentDealers.map(d => {
        const pricesStr = Object.entries(d.prices || {}).map(([k, v]) => `${k}: Rs.${v}`).join('; ');
        const prodsStr = (d.products || []).join('; ');
        return [
          `"${d.id}"`,
          `"${(d.name || '').replace(/"/g, '""')}"`,
          `"${d.phone_display || ''}"`,
          `"${d.sales_area || ''}"`,
          `"${d.district || ''}"`,
          `"${(d.address || '').replace(/"/g, '""')}"`,
          `"${d.pincode || ''}"`,
          `"${(d.sales_officer.name || '').replace(/"/g, '""')}"`,
          `"${d.sales_officer.phone_display || ''}"`,
          `"${d.sales_officer.email || ''}"`,
          `"${d.amenities.is_24x7 ? 'Yes' : 'No'}"`,
          `"${d.amenities.is_pfs ? 'Yes' : 'No'}"`,
          `"${d.amenities.has_ev ? 'Yes' : 'No'}"`,
          `"${d.amenities.has_toilet ? 'Yes' : 'No'}"`,
          `"${(d.amenities.has_digital_air || d.amenities.has_nitrogen) ? 'Yes' : 'No'}"`,
          `"${prodsStr}"`,
          `"${pricesStr}"`,
          `"${d.lat || ''}"`,
          `"${d.lng || ''}"`
        ].join(',');
      });

      const csvContent = "data:text/csv;charset=utf-8," + [headers.join(','), ...rows].join('\\n');
      const encodedUri = encodeURI(csvContent);
      const link = document.createElement("a");
      link.setAttribute("href", encodedUri);
      link.setAttribute("download", `bpcl_belgaum_dealers_${currentDealers.length}.csv`);
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    }

    async function reloadFromSource() {
      alert('This is the standalone portable edition.\\n\\nTo sync with any newly updated Excel file, double-click run_app.bat or run: python data_processor.py');
    }
"""

old_export_js = """    // Export functionality
    function exportData(format) {
      const q = encodeURIComponent(document.getElementById('searchInput').value.trim());
      const salesArea = encodeURIComponent(document.getElementById('salesAreaFilter').value);
      const district = encodeURIComponent(document.getElementById('districtFilter').value);
      const officer = encodeURIComponent(document.getElementById('officerFilter').value);

      const url = `/api/export?format=${format}&q=${q}&sales_area=${salesArea}&district=${district}&officer=${officer}`;
      window.open(url, '_blank');
    }

    // Reload from Excel
    async function reloadFromSource() {
      const btn = document.getElementById('reloadBtn');
      const origText = btn.innerHTML;
      btn.innerHTML = `<i data-lucide="loader" class="w-4 h-4 animate-spin"></i><span>Syncing...</span>`;
      btn.disabled = true;

      try {
        const res = await fetch('/api/reload', { method: 'POST' });
        const result = await res.json();
        if (result.status === 'ok') {
          await fetchDealersData();
          alert(`Successfully synced with Excel! Loaded ${result.count} dealers.`);
        } else {
          alert(`Error syncing: ${result.message}`);
        }
      } catch (e) {
        alert(`Error syncing: ${e.message}`);
      } finally {
        btn.innerHTML = origText;
        btn.disabled = false;
        lucide.createIcons();
      }
    }"""

standalone_html = html_content.replace(old_fetch, replacement_js)
standalone_html = standalone_html.replace(old_export_js, client_export_js)

with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
    f.write(standalone_html)

print(f"Generated standalone offline file: {OUTPUT_PATH}")
