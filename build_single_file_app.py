"""
Single-file Mobile-First BPCL Dealer Portal Builder
Generates a standalone, ultra-fast, mobile-optimized HTML file with embedded data.
Includes:
- Official BPCL Logo (inline SVG & PWA assets)
- PWA Mobile Installation Popup (Chrome/Android & iOS Safari)
- Manage Sites View (Separate menu for all sites)
- Add & Edit Sites capabilities with persistent localStorage
- Export Data (JSON & CSV) and Reset to Baseline (410 outlets)
- Territory Leadership (Neeraj Jain & Rohit Gangwar)
- Sales & Engineering Officers contacts & direct calling/emailing
- 100% Offline Progressive Web App capability
"""

import json
import os
import re
import pandas as pd
from data_processor import process_dealers
from pin_assets import (
    PIN_BLUE_B64, PIN_ORANGE_B64, PIN_GREEN_B64, PIN_PURPLE_B64, PIN_INDIGO_B64
)
from qr_assets import (
    SITE_QR_URL, SITE_QR_CARD_B64
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXCEL_PATH = os.path.join(BASE_DIR, 'Contact details belgaum dealers.xlsx')
SVG_PATH = os.path.join(BASE_DIR, 'bpcl_logo.svg')

# Read SVG content
with open(SVG_PATH, 'r', encoding='utf-8') as f:
    bpcl_svg_content = f.read().strip()

def get_optimized_dealers():
    try:
        raw_dealers = process_dealers(EXCEL_PATH)
    except PermissionError:
        existing_index = os.path.join(BASE_DIR, 'index.html')
        if os.path.exists(existing_index):
            with open(existing_index, 'r', encoding='utf-8') as f:
                txt = f.read()
            m = re.search(r'const BASE_DEALERS_DATA = (\[.*?\]);', txt, re.S)
            if m:
                print("Note: Excel file is locked; reusing 410 dealer records from existing index.html.")
                return json.loads(m.group(1))
        raise
    optimized = []
    
    for d in raw_dealers:
        amen = d['amenities']
        opt = {
            'id': d['id'],
            'name': d['name'],
            'phone': d['phone'],
            'phone_disp': d['phone_display'],
            'has_phone': d['has_phone'],
            'email': d.get('email', ''),
            'area': d['sales_area'],
            'dist': d['district'],
            'addr': d['address'],
            'pin': d['pincode'],
            'lat': d['lat'],
            'lng': d['lng'],
            'so': {
                'name': d['sales_officer']['name'],
                'phone': d['sales_officer']['phone'],
                'phone_disp': d['sales_officer']['phone_display'],
                'email': d['sales_officer']['email']
            },
            'eo': {
                'name': d['engineering_officer']['name'],
                'phone': d['engineering_officer']['phone'],
                'phone_disp': d['engineering_officer']['phone_display'],
                'email': d['engineering_officer']['email']
            },
            'tc': {
                'name': d['coordinator']['name'],
                'phone': d['coordinator']['phone'],
                'phone_disp': d['coordinator']['phone_display'],
                'email': d['coordinator']['email']
            },
            'tm': {
                'name': d['manager']['name'],
                'phone': d['manager']['phone'],
                'phone_disp': d['manager']['phone_display'],
                'email': d['manager']['email']
            },
            'prods': d['products'],
            'prices': d['prices'],
            'amen': {
                'is_24x7': amen.get('is_24x7', False),
                'is_pfs': amen.get('is_pfs', False),
                'has_ev': amen.get('has_ev', False),
                'has_toilet': amen.get('has_toilet', False),
                'has_air': amen.get('has_digital_air', False) or amen.get('has_nitrogen', False),
                'has_nitrogen': amen.get('has_nitrogen', False),
                'has_mak': amen.get('has_mak_lubes', False),
                'has_water': amen.get('has_free_water', False),
                'has_parking': amen.get('has_parking', False),
                'has_upi': amen.get('accepts_upi', False),
                'has_card': amen.get('accepts_cards', False),
                'has_fleet': amen.get('has_smart_fleet', False)
            },
            'url': d['website']
        }
        optimized.append(opt)
    return optimized

dealers_list = get_optimized_dealers()
dealers_json = json.dumps(dealers_list, separators=(',', ':'))

print(f"Processed {len(dealers_list)} dealers.")
print(f"Optimized JSON size: {len(dealers_json)/1024:.2f} KB")

# Build the complete HTML template
html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
  <meta name="theme-color" content="#002b66">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
  <meta name="apple-mobile-web-app-title" content="BPCL Dealers">
  <meta name="application-name" content="BPCL Dealers">
  <meta name="description" content="BPCL Belgaum Territory Dealer Directory, Contacts & Infrastructure">
  <title>BPCL Belgaum Territory - Dealer Directory</title>

  <!-- PWA Manifest & App Icons -->
  <link rel="manifest" href="manifest.json">
  <link rel="apple-touch-icon" href="apple-touch-icon.png">
  <link rel="icon" type="image/png" sizes="192x192" href="icon-192.png">
  <link rel="icon" type="image/png" sizes="32x32" href="favicon.png">

  <!-- Google Fonts: Inter -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">

  <!-- Leaflet Map CSS & JS -->
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>

  <style>
    :root {{
      --bpcl-navy: #002b66;
      --bpcl-blue: #0044a8;
      --bpcl-light-blue: #e8f0fe;
      --bpcl-yellow: #fdb813;
      --bpcl-gold: #e5a50a;
      --bpcl-green: #00875a;
      --bpcl-whatsapp: #25d366;
      --slate-50: #f8fafc;
      --slate-100: #f1f5f9;
      --slate-200: #e2e8f0;
      --slate-300: #cbd5e1;
      --slate-400: #94a3b8;
      --slate-500: #64748b;
      --slate-600: #475569;
      --slate-700: #334155;
      --slate-800: #1e293b;
      --slate-900: #0f172a;
      --safe-bottom: env(safe-area-inset-bottom, 0px);
    }}

    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      -webkit-tap-highlight-color: transparent;
    }}

    body {{
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      background-color: #f3f6f9;
      color: var(--slate-800);
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      padding-bottom: calc(72px + var(--safe-bottom));
      overflow-x: hidden;
    }}

    /* Top App Bar */
    .top-header {{
      background: linear-gradient(135deg, #001f4d 0%, var(--bpcl-navy) 60%, #003e99 100%);
      color: white;
      padding: 8px 12px;
      position: sticky;
      top: 0;
      z-index: 50;
      box-shadow: 0 4px 14px rgba(0, 20, 50, 0.25);
      border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    }}

    .header-content {{
      max-width: 1200px;
      margin: 0 auto;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }}

    .brand-section {{
      display: flex;
      align-items: center;
      gap: 8px;
      text-decoration: none;
      color: inherit;
      min-width: 0;
    }}

    .bp-emblem-wrap {{
      width: 36px;
      height: 36px;
      border-radius: 50%;
      background: #ffffff;
      padding: 3px;
      display: flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 2px 6px rgba(0,0,0,0.3);
      border: 2px solid var(--bpcl-yellow);
      flex-shrink: 0;
    }}
    .bp-emblem-wrap svg {{
      width: 100%;
      height: 100%;
      display: block;
    }}

    .brand-text {{
      display: flex;
      flex-direction: column;
      justify-content: center;
      min-width: 0;
    }}

    .brand-title {{
      font-size: 13.5px;
      font-weight: 800;
      letter-spacing: -0.2px;
      white-space: nowrap;
      line-height: 1.2;
      color: #ffffff;
    }}

    .brand-subtitle {{
      font-size: 10.5px;
      color: rgba(255, 255, 255, 0.8);
      white-space: nowrap;
      line-height: 1.2;
      display: flex;
      align-items: center;
      gap: 4px;
    }}

    .territory-pill {{
      background: rgba(253, 184, 19, 0.2);
      border: 1px solid rgba(253, 184, 19, 0.5);
      color: #fdb813;
      font-size: 8.5px;
      font-weight: 800;
      padding: 0 4px;
      border-radius: 4px;
      text-transform: uppercase;
      letter-spacing: 0.3px;
    }}

    .header-actions {{
      display: flex;
      align-items: center;
      gap: 5px;
      flex-shrink: 0;
    }}

    /* Refined Action Buttons */
    .header-pill-install {{
      background: linear-gradient(135deg, #fdb813 0%, #f59e0b 100%);
      color: #002b66;
      border: none;
      height: 30px;
      padding: 0 9px;
      border-radius: 15px;
      font-size: 10.5px;
      font-weight: 800;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 3px;
      box-shadow: 0 2px 5px rgba(253, 184, 19, 0.35);
      transition: transform 0.15s, opacity 0.15s;
    }}
    .header-pill-install:active {{
      transform: scale(0.95);
    }}

    .header-btn-add {{
      background: rgba(16, 185, 129, 0.18);
      border: 1px solid rgba(16, 185, 129, 0.45);
      color: #34d399;
      height: 30px;
      padding: 0 8px;
      border-radius: 15px;
      font-size: 10.5px;
      font-weight: 700;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 3px;
      transition: all 0.15s;
    }}
    .header-btn-add:active {{
      background: rgba(16, 185, 129, 0.3);
      transform: scale(0.95);
    }}

    .header-btn-icon {{
      width: 30px;
      height: 30px;
      border-radius: 50%;
      background: rgba(255, 255, 255, 0.12);
      border: 1px solid rgba(255, 255, 255, 0.22);
      color: white;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      transition: all 0.15s;
    }}
    .header-btn-icon:active {{
      background: rgba(255, 255, 255, 0.25);
      transform: scale(0.94);
    }}

    /* Search & Sticky Subheader */
    .search-sticky-container {{
      background: #ffffff;
      border-bottom: 1px solid var(--slate-200);
      position: sticky;
      top: 50px;
      z-index: 45;
      box-shadow: 0 2px 8px rgba(0,0,0,0.03);
    }}

    .search-bar-wrap {{
      max-width: 1200px;
      margin: 0 auto;
      padding: 10px 16px 6px;
    }}

    .search-input-box {{
      position: relative;
      display: flex;
      align-items: center;
      width: 100%;
    }}

    .search-icon {{
      position: absolute;
      left: 12px;
      color: var(--slate-400);
      pointer-events: none;
    }}

    .search-input {{
      width: 100%;
      height: 44px;
      padding: 0 40px 0 38px;
      background: var(--slate-50);
      border: 1.5px solid var(--slate-200);
      border-radius: 12px;
      font-size: 14px;
      color: var(--slate-800);
      font-family: inherit;
      outline: none;
      transition: all 0.2s;
    }}
    .search-input:focus {{
      background: #ffffff;
      border-color: var(--bpcl-blue);
      box-shadow: 0 0 0 3px rgba(0, 68, 168, 0.15);
    }}

    .clear-search-btn {{
      position: absolute;
      right: 10px;
      background: var(--slate-200);
      color: var(--slate-600);
      border: none;
      width: 24px;
      height: 24px;
      border-radius: 50%;
      display: none;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      font-size: 12px;
    }}

    /* Scrollable Filter Chips */
    .chip-scroll-container {{
      max-width: 1200px;
      margin: 0 auto;
      padding: 6px 16px 10px;
      display: flex;
      align-items: center;
      gap: 6px;
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;
      scrollbar-width: none;
    }}
    .chip-scroll-container::-webkit-scrollbar {{
      display: none;
    }}

    .filter-chip {{
      flex-shrink: 0;
      padding: 6px 12px;
      background: var(--slate-100);
      border: 1px solid var(--slate-200);
      border-radius: 20px;
      font-size: 12px;
      font-weight: 500;
      color: var(--slate-700);
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 4px;
      user-select: none;
      transition: all 0.15s;
    }}
    .filter-chip.active {{
      background: var(--bpcl-navy);
      border-color: var(--bpcl-navy);
      color: white;
      font-weight: 600;
    }}

    /* Main Container */
    .main-container {{
      max-width: 1200px;
      margin: 0 auto;
      padding: 12px 16px 24px;
      width: 100%;
      flex: 1;
    }}

    /* Leadership Strip */
    .leadership-strip {{
      background: #ffffff;
      border: 1.5px solid var(--slate-200);
      border-left: 4px solid var(--bpcl-yellow);
      border-radius: 12px;
      padding: 10px 14px;
      margin-bottom: 12px;
      box-shadow: 0 1px 3px rgba(0,0,0,0.02);
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}

    .leader-box {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 6px;
      font-size: 12px;
    }}
    .leader-title {{
      display: flex;
      align-items: center;
      gap: 6px;
      color: var(--slate-800);
    }}
    .link-action {{
      color: var(--bpcl-blue);
      font-weight: 600;
      text-decoration: none;
      display: inline-flex;
      align-items: center;
      gap: 4px;
      background: var(--slate-50);
      padding: 3px 8px;
      border-radius: 6px;
      border: 1px solid var(--slate-200);
    }}

    /* Results Bar & View Toggles */
    .results-bar {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 12px;
      gap: 8px;
    }}

    .results-count {{
      font-size: 13px;
      color: var(--slate-600);
    }}
    .results-count strong {{
      color: var(--slate-900);
      font-weight: 700;
    }}

    .view-toggles {{
      display: flex;
      background: var(--slate-200);
      padding: 2px;
      border-radius: 8px;
      gap: 2px;
    }}

    .view-btn {{
      background: transparent;
      border: none;
      padding: 6px 10px;
      border-radius: 6px;
      font-size: 12px;
      font-weight: 600;
      color: var(--slate-600);
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 4px;
      transition: all 0.15s;
    }}
    .view-btn.active {{
      background: #ffffff;
      color: var(--bpcl-blue);
      box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }}

    /* Dealer Cards Grid */
    .dealer-cards-grid {{
      display: grid;
      grid-template-columns: 1fr;
      gap: 12px;
    }}
    @media (min-width: 680px) {{
      .dealer-cards-grid {{
        grid-template-columns: repeat(2, 1fr);
      }}
    }}
    @media (min-width: 1040px) {{
      .dealer-cards-grid {{
        grid-template-columns: repeat(3, 1fr);
      }}
    }}

    /* Dealer Card */
    .dealer-card {{
      background: #ffffff;
      border-radius: 14px;
      border: 1px solid var(--slate-200);
      padding: 14px;
      box-shadow: 0 1px 4px rgba(0,0,0,0.03);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 10px;
      position: relative;
      transition: transform 0.15s, box-shadow 0.15s;
    }}
    .dealer-card:active {{
      transform: scale(0.99);
    }}

    .card-top {{
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 8px;
      margin-bottom: 4px;
    }}

    .roid-tag {{
      font-size: 11px;
      font-weight: 700;
      background: var(--bpcl-light-blue);
      color: var(--bpcl-blue);
      padding: 3px 6px;
      border-radius: 6px;
      letter-spacing: 0.2px;
      flex-shrink: 0;
    }}

    .badge-group {{
      display: flex;
      gap: 4px;
      flex-wrap: wrap;
      justify-content: flex-end;
    }}

    .badge {{
      font-size: 10px;
      font-weight: 600;
      padding: 2px 6px;
      border-radius: 4px;
      background: var(--slate-100);
      color: var(--slate-600);
    }}
    .badge-247 {{
      background: #fef3c7;
      color: #92400e;
    }}
    .badge-pfs {{
      background: #dcfce7;
      color: #166534;
    }}
    .badge-custom {{
      background: #f3e8ff;
      color: #7e22ce;
      border: 1px solid #d8b4fe;
    }}

    .card-title {{
      font-size: 15px;
      font-weight: 700;
      color: var(--slate-900);
      line-height: 1.25;
      margin-bottom: 4px;
      cursor: pointer;
    }}
    .card-title:hover {{
      color: var(--bpcl-blue);
    }}

    .card-location {{
      font-size: 12px;
      color: var(--slate-500);
      display: flex;
      align-items: center;
      gap: 4px;
      margin-bottom: 8px;
    }}
    .card-location svg {{
      flex-shrink: 0;
      color: var(--slate-400);
    }}

    .card-contact-box {{
      background: var(--slate-50);
      border-radius: 8px;
      padding: 8px 10px;
      display: flex;
      flex-direction: column;
      gap: 4px;
      font-size: 12px;
      border: 1px solid var(--slate-100);
    }}

    .contact-row {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
    }}
    .contact-label {{
      color: var(--slate-500);
    }}
    .contact-value {{
      font-weight: 600;
      color: var(--slate-800);
    }}

    .card-prices {{
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 11px;
      margin-top: 4px;
      color: var(--slate-600);
      border-top: 1px dashed var(--slate-200);
      padding-top: 6px;
    }}
    .card-prices strong {{
      color: #059669;
      font-weight: 700;
    }}

    .card-actions {{
      display: grid;
      grid-template-columns: 1fr 1fr auto auto;
      gap: 6px;
      margin-top: 4px;
    }}

    .btn-action {{
      height: 38px;
      border-radius: 8px;
      font-size: 12px;
      font-weight: 600;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 5px;
      text-decoration: none;
      border: none;
      cursor: pointer;
      transition: all 0.15s;
    }}
    .btn-call {{
      background: #e6f4ea;
      color: #137333;
    }}
    .btn-call:active {{
      background: #ceead6;
    }}
    .btn-wa {{
      background: #e6f8ee;
      color: #0f8544;
    }}
    .btn-wa:active {{
      background: #cbf2db;
    }}
    .btn-icon-only {{
      width: 38px;
      background: var(--slate-100);
      color: var(--slate-600);
    }}
    .btn-icon-only:active {{
      background: var(--slate-200);
    }}

    /* Table View Container */
    .table-container {{
      background: #ffffff;
      border-radius: 14px;
      border: 1px solid var(--slate-200);
      overflow-x: auto;
      box-shadow: 0 1px 4px rgba(0,0,0,0.02);
      display: none;
    }}

    .dir-table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 12px;
      text-align: left;
    }}
    .dir-table th {{
      background: var(--slate-50);
      color: var(--slate-600);
      font-weight: 600;
      padding: 10px 12px;
      border-bottom: 1px solid var(--slate-200);
      white-space: nowrap;
    }}
    .dir-table td {{
      padding: 10px 12px;
      border-bottom: 1px solid var(--slate-100);
      vertical-align: middle;
    }}
    .dir-table tr:hover td {{
      background: var(--slate-50);
    }}

    /* Map View & Floating Elements */
    .map-container {{
      background: #ffffff;
      border-radius: 16px;
      border: 1px solid var(--slate-200);
      padding: 10px;
      box-shadow: 0 1px 4px rgba(0,0,0,0.02);
      display: none;
      position: relative;
    }}
    #mapView {{
      height: 72vh;
      min-height: 440px;
      width: 100%;
      border-radius: 12px;
      z-index: 10;
    }}

    /* Top Map Floating Toolbar */
    .map-top-bar {{
      position: absolute;
      top: 18px;
      left: 18px;
      right: 18px;
      z-index: 500;
      display: flex;
      gap: 8px;
      align-items: center;
      justify-content: space-between;
      pointer-events: none;
    }}
    .map-top-bar > * {{
      pointer-events: auto;
    }}

    .map-btn-gps {{
      background: linear-gradient(135deg, #002b66 0%, #0044a8 100%);
      color: white;
      border: 1px solid rgba(255,255,255,0.25);
      padding: 7px 13px;
      border-radius: 20px;
      font-size: 11.5px;
      font-weight: 700;
      display: flex;
      align-items: center;
      gap: 6px;
      box-shadow: 0 3px 10px rgba(0, 43, 102, 0.35);
      cursor: pointer;
      transition: all 0.2s;
    }}
    .map-btn-gps:hover {{
      background: #001f4d;
      transform: translateY(-1px);
    }}
    .map-btn-gps.active {{
      background: linear-gradient(135deg, #059669 0%, #10b981 100%);
      box-shadow: 0 3px 10px rgba(16, 185, 129, 0.4);
    }}

    .map-btn-tool {{
      background: white;
      color: #1e293b;
      border: 1px solid #cbd5e1;
      padding: 7px 11px;
      border-radius: 20px;
      font-size: 11px;
      font-weight: 600;
      display: flex;
      align-items: center;
      gap: 4px;
      box-shadow: 0 2px 6px rgba(0,0,0,0.08);
      cursor: pointer;
      transition: all 0.15s;
    }}
    .map-btn-tool:hover {{
      background: #f8fafc;
      border-color: #94a3b8;
    }}

    /* Nearest Stations Floating Drawer */
    .nearest-drawer {{
      position: absolute;
      bottom: 12px;
      left: 12px;
      right: 12px;
      background: white;
      border-radius: 16px;
      box-shadow: 0 4px 20px rgba(0,0,0,0.18);
      border: 1px solid #e2e8f0;
      z-index: 500;
      display: flex;
      flex-direction: column;
      transform: translateY(0);
      transition: transform 0.3s cubic-bezier(0.16, 1, 0.3, 1);
      max-height: 280px;
    }}
    .nearest-drawer.minimized {{
      transform: translateY(calc(100% - 40px));
    }}

    .nearest-header {{
      padding: 8px 14px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      border-bottom: 1px solid #f1f5f9;
      cursor: pointer;
      background: #fafafa;
      border-top-left-radius: 16px;
      border-top-right-radius: 16px;
      user-select: none;
    }}
    .nearest-drag-handle {{
      width: 32px;
      height: 4px;
      background: #cbd5e1;
      border-radius: 2px;
      margin: 0 auto 5px;
    }}

    .nearest-cards-container {{
      overflow-x: auto;
      overflow-y: hidden;
      padding: 10px 12px;
      display: flex;
      gap: 10px;
      -webkit-overflow-scrolling: touch;
    }}

    .nearest-station-card {{
      background: #ffffff;
      border: 1px solid #e2e8f0;
      border-radius: 12px;
      padding: 9px 11px;
      min-width: 220px;
      max-width: 240px;
      flex-shrink: 0;
      box-shadow: 0 1px 4px rgba(0,0,0,0.04);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      transition: all 0.15s;
      cursor: pointer;
    }}
    .nearest-station-card:hover {{
      transform: translateY(-2px);
      border-color: #0044a8;
      box-shadow: 0 4px 10px rgba(0,68,168,0.12);
    }}
    .nearest-station-card.active {{
      border: 2px solid #0044a8;
      background: #f8faff;
    }}

    .nearest-dist-badge {{
      background: #e0f2fe;
      color: #0369a1;
      font-size: 10.5px;
      font-weight: 800;
      padding: 2px 7px;
      border-radius: 10px;
      display: inline-flex;
      align-items: center;
      gap: 3px;
    }}

    /* User GPS pulsating radar marker */
    .gps-marker {{
      position: relative;
      width: 22px;
      height: 22px;
    }}
    .gps-dot {{
      width: 14px;
      height: 14px;
      background: #0066ff;
      border: 3px solid #ffffff;
      border-radius: 50%;
      box-shadow: 0 0 8px rgba(0, 102, 255, 0.7);
      position: absolute;
      top: 50%;
      left: 50%;
      transform: translate(-50%, -50%);
      z-index: 2;
    }}
    .gps-pulse {{
      width: 44px;
      height: 44px;
      background: rgba(0, 102, 255, 0.28);
      border-radius: 50%;
      position: absolute;
      top: 50%;
      left: 50%;
      transform: translate(-50%, -50%);
      animation: gpsPulse 2s infinite ease-out;
      z-index: 1;
    }}
    @keyframes gpsPulse {{
      0% {{ transform: translate(-50%, -50%) scale(0.3); opacity: 1; }}
      100% {{ transform: translate(-50%, -50%) scale(1.6); opacity: 0; }}
    }}

    .ro-pin-icon {{
      filter: drop-shadow(0 2px 4px rgba(0,0,0,0.32));
      transition: transform 0.15s ease-out;
      cursor: pointer;
    }}
    .ro-pin-icon:hover {{
      transform: scale(1.22);
      z-index: 1000 !important;
    }}

    /* Manage Sites View */
    .manage-container {{
      display: none;
      flex-direction: column;
      gap: 14px;
    }}
    .manage-hero {{
      background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
      color: white;
      padding: 16px;
      border-radius: 14px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }}
    @media (min-width: 640px) {{
      .manage-hero {{
        flex-direction: row;
        align-items: center;
        justify-content: space-between;
      }}
    }}
    .manage-actions-row {{
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }}

    .manage-card {{
      background: #ffffff;
      border-radius: 12px;
      border: 1px solid var(--slate-200);
      padding: 12px 14px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      box-shadow: 0 1px 3px rgba(0,0,0,0.02);
    }}
    .manage-card-header {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }}
    .manage-btns {{
      display: flex;
      align-items: center;
      gap: 6px;
    }}

    /* Mobile Bottom Navigation Bar */
    .bottom-nav {{
      position: fixed;
      bottom: 0;
      left: 0;
      right: 0;
      height: calc(58px + var(--safe-bottom));
      padding-bottom: var(--safe-bottom);
      background: #ffffff;
      border-top: 1px solid var(--slate-200);
      display: flex;
      align-items: center;
      justify-content: space-around;
      z-index: 48;
      box-shadow: 0 -2px 10px rgba(0,0,0,0.05);
    }}

    .nav-item {{
      flex: 1;
      height: 100%;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 3px;
      background: none;
      border: none;
      color: var(--slate-500);
      font-size: 10px;
      font-weight: 600;
      cursor: pointer;
      text-decoration: none;
      user-select: none;
    }}
    .nav-item.active {{
      color: var(--bpcl-blue);
    }}
    .nav-item svg {{
      width: 20px;
      height: 20px;
    }}

    /* Bottom Sheet / Modal (Mobile First) */
    .modal-overlay {{
      position: fixed;
      inset: 0;
      background: rgba(15, 23, 42, 0.6);
      backdrop-filter: blur(4px);
      z-index: 100;
      display: none;
      align-items: flex-end;
      justify-content: center;
    }}
    @media (min-width: 640px) {{
      .modal-overlay {{
        align-items: center;
        padding: 20px;
      }}
    }}

    .modal-sheet {{
      background: #ffffff;
      width: 100%;
      max-width: 600px;
      border-radius: 20px 20px 0 0;
      max-height: 90vh;
      display: flex;
      flex-direction: column;
      overflow: hidden;
      box-shadow: 0 -10px 25px rgba(0,0,0,0.2);
      animation: slideUp 0.25s cubic-bezier(0.16, 1, 0.3, 1);
    }}
    @media (min-width: 640px) {{
      .modal-sheet {{
        border-radius: 16px;
        max-height: 85vh;
        animation: fadeIn 0.2s ease-out;
      }}
    }}

    @keyframes slideUp {{
      from {{ transform: translateY(100%); }}
      to {{ transform: translateY(0); }}
    }}
    @keyframes fadeIn {{
      from {{ opacity: 0; transform: scale(0.96); }}
      to {{ opacity: 1; transform: scale(1); }}
    }}

    .modal-handle-bar {{
      width: 36px;
      height: 4px;
      background: var(--slate-300);
      border-radius: 2px;
      margin: 8px auto 4px;
    }}

    .modal-header {{
      padding: 12px 18px 16px;
      background: linear-gradient(135deg, var(--bpcl-navy) 0%, var(--bpcl-blue) 100%);
      color: white;
      position: relative;
    }}

    .modal-close-btn {{
      position: absolute;
      right: 14px;
      top: 14px;
      background: rgba(255,255,255,0.15);
      border: none;
      color: white;
      width: 28px;
      height: 28px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      font-size: 14px;
    }}

    .modal-body {{
      padding: 16px 18px;
      overflow-y: auto;
      -webkit-overflow-scrolling: touch;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }}

    .modal-quick-actions {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 8px;
    }}

    .modal-action-btn {{
      height: 48px;
      border-radius: 10px;
      color: white;
      text-decoration: none;
      font-size: 12px;
      font-weight: 700;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 2px;
    }}

    .detail-card {{
      background: var(--slate-50);
      border: 1px solid var(--slate-200);
      border-radius: 10px;
      padding: 12px;
    }}
    .detail-title {{
      font-size: 11px;
      font-weight: 700;
      color: var(--slate-500);
      text-transform: uppercase;
      letter-spacing: 0.5px;
      margin-bottom: 6px;
      display: flex;
      align-items: center;
      gap: 4px;
    }}

    .amenities-grid {{
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 8px;
      font-size: 12px;
    }}
    .amenity-item {{
      display: flex;
      align-items: center;
      gap: 6px;
      color: var(--slate-700);
    }}
    .amenity-item.active {{
      font-weight: 600;
      color: var(--slate-900);
    }}

    /* Form Styles for Add/Edit Site */
    .form-row {{
      display: grid;
      grid-template-columns: 1fr;
      gap: 10px;
    }}
    @media (min-width: 480px) {{
      .form-row.two-col {{
        grid-template-columns: 1fr 1fr;
      }}
    }}
    .form-group {{
      display: flex;
      flex-direction: column;
      gap: 4px;
    }}
    .form-group label {{
      font-size: 11px;
      font-weight: 700;
      color: var(--slate-600);
      text-transform: uppercase;
    }}
    .form-control {{
      height: 38px;
      background: var(--slate-50);
      border: 1.5px solid var(--slate-200);
      border-radius: 8px;
      padding: 0 10px;
      font-size: 13px;
      font-family: inherit;
      color: var(--slate-800);
      outline: none;
    }}
    .form-control:focus {{
      border-color: var(--bpcl-blue);
      background: #ffffff;
    }}
    textarea.form-control {{
      height: auto;
      padding: 8px 10px;
    }}

    .checkbox-pills-wrap {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }}
    .check-pill {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: var(--slate-100);
      border: 1px solid var(--slate-200);
      border-radius: 20px;
      padding: 6px 12px;
      font-size: 11px;
      font-weight: 600;
      cursor: pointer;
      user-select: none;
    }}
    .check-pill input {{
      cursor: pointer;
    }}

    /* Installation Popup Specifics */
    .install-modal-content {{
      text-align: center;
      padding: 24px 20px;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 14px;
    }}
    .install-logo-wrap {{
      width: 76px;
      height: 76px;
      border-radius: 18px;
      background: #ffffff;
      padding: 6px;
      box-shadow: 0 8px 24px rgba(0, 43, 102, 0.25);
      border: 2px solid var(--bpcl-yellow);
    }}
    .install-perks {{
      background: var(--slate-50);
      border-radius: 12px;
      border: 1px solid var(--slate-200);
      padding: 12px;
      width: 100%;
      text-align: left;
      font-size: 12px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }}

    /* Toast Notification (Z-Index 9999) */
    .toast-msg {{
      position: fixed;
      top: 24px;
      left: 50%;
      transform: translateX(-50%) translateY(-20px);
      background: #0f172a;
      color: white;
      padding: 10px 20px;
      border-radius: 30px;
      font-size: 13px;
      font-weight: 600;
      box-shadow: 0 6px 20px rgba(0,0,0,0.3);
      z-index: 9999;
      opacity: 0;
      pointer-events: none;
      transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1);
      display: flex;
      align-items: center;
      gap: 8px;
    }}
    .toast-msg.show {{
      opacity: 1;
      transform: translateX(-50%) translateY(0);
    }}

    .empty-state {{
      text-align: center;
      padding: 40px 20px;
      background: white;
      border-radius: 16px;
      border: 1px solid var(--slate-200);
      display: none;
    }}
    .empty-state svg {{
      width: 48px;
      height: 48px;
      color: var(--slate-400);
      margin-bottom: 12px;
    }}
  </style>
</head>
<body>

  <!-- TOP HEADER -->
  <header class="top-header">
    <div class="header-content">
      <div class="brand-section">
        <div class="bp-emblem-wrap" title="Bharat Petroleum">
          {bpcl_svg_content}
        </div>
        <div class="brand-text">
          <div class="brand-title">Bharat Petroleum</div>
          <div class="brand-subtitle">
            <span class="territory-pill">Belgaum</span>
            <span><span id="headerTotalCount">{len(dealers_list)}</span> Outlets</span>
          </div>
        </div>
      </div>

      <div class="header-actions">
        <!-- Install PWA App Button -->
        <button id="btnHeaderInstall" onclick="triggerInstallPrompt()" class="header-pill-install" title="Install Mobile App">
          <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
          <span>Install</span>
        </button>

        <!-- Quick Add Site Button -->
        <button onclick="openSiteEditModal()" class="header-btn-add" title="Add New Retail Outlet">
          <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
          <span>Add</span>
        </button>

        <!-- Filter Icon Button -->
        <button onclick="openFilterModal()" class="header-btn-icon" title="Filter Options">
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/></svg>
        </button>
      </div>
    </div>
  </header>

  <!-- STICKY SEARCH & FILTER CHIPS -->
  <div class="search-sticky-container">
    <div class="search-bar-wrap">
      <div class="search-input-box">
        <svg class="search-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
        <input type="search" id="searchInput" class="search-input" placeholder="Search RO Name, ROID, Email, Officer, Town..." autocomplete="off">
        <button id="clearSearchBtn" class="clear-search-btn" onclick="clearSearch()">✕</button>
      </div>
    </div>

    <!-- Quick Filter Chips Carousel -->
    <div class="chip-scroll-container">
      <div class="filter-chip active" id="chip-area-all" onclick="setSalesAreaFilter('')">All Areas (<span id="countAreaAll">410</span>)</div>
      <div class="filter-chip" id="chip-nearest" onclick="toggleGPSFilter()">📍 Nearest</div>
      <div class="filter-chip" id="chip-qr" onclick="openQrModal()">📱 Site QR</div>
      <div class="filter-chip" id="chip-area-desur" onclick="setSalesAreaFilter('Desur Retail')">Desur (<span id="countAreaDesur">92</span>)</div>
      <div class="filter-chip" id="chip-area-desur2" onclick="setSalesAreaFilter('Desur 2 Retail')">Desur 2 (<span id="countAreaDesur2">73</span>)</div>
      <div class="filter-chip" id="chip-area-haveri" onclick="setSalesAreaFilter('Haveri Retail')">Haveri (<span id="countAreaHaveri">89</span>)</div>
      <div class="filter-chip" id="chip-area-bagalkot" onclick="setSalesAreaFilter('Bagalkot-retail')">Bagalkot (<span id="countAreaBagalkot">83</span>)</div>
      <div class="filter-chip" id="chip-area-dharwad" onclick="setSalesAreaFilter('Dharwad Retail')">Dharwad (<span id="countAreaDharwad">73</span>)</div>
      
      <span style="color: var(--slate-300);">|</span>
      
      <div class="filter-chip" id="chip-pill-247" onclick="togglePill('is_24x7')">🕒 24x7</div>
      <div class="filter-chip" id="chip-pill-pfs" onclick="togglePill('is_pfs')">⭐ PFS</div>
      <div class="filter-chip" id="chip-pill-ev" onclick="togglePill('has_ev')">⚡ EV Hub</div>
      <div class="filter-chip" id="chip-pill-toilet" onclick="togglePill('has_toilet')">🚻 Restroom</div>
      <div class="filter-chip" id="chip-pill-air" onclick="togglePill('has_air')">💨 Free Air</div>
    </div>
  </div>

  <!-- MAIN CONTAINER -->
  <main class="main-container">
    
    <!-- Leadership & Territory Administration Strip -->
    <div class="leadership-strip">
      <div class="leader-box">
        <div class="leader-title">
          <span style="display:inline-block; width:8px; height:8px; border-radius:50%; background:#0044a8;"></span>
          <strong>TM: Neeraj Jain</strong>
          <span style="color: var(--slate-400);">•</span>
          <span style="color: var(--slate-600);">Territory Manager</span>
        </div>
        <div style="display:flex; align-items:center; gap:10px;">
          <a href="tel:9414047253" class="link-action">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
            <span>94140 47253</span>
          </a>
          <a href="mailto:neerajjain@bharatpetroleum.in" class="link-action">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>
            <span>Email</span>
          </a>
        </div>
      </div>

      <div class="leader-box" style="border-top: 1px solid #f1f5f9; padding-top: 4px;">
        <div class="leader-title">
          <span style="display:inline-block; width:8px; height:8px; border-radius:50%; background:#10b981;"></span>
          <strong>TC: Rohit Gangwar</strong>
          <span style="color: var(--slate-400);">•</span>
          <span style="color: var(--slate-600);">Territory Coordinator</span>
        </div>
        <div style="display:flex; align-items:center; gap:10px;">
          <a href="tel:9909022880" class="link-action">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
            <span>99090 22880</span>
          </a>
          <a href="mailto:rohitgangwar@bharatpetroleum.in" class="link-action">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>
            <span>Email</span>
          </a>
        </div>
      </div>
    </div>

    <!-- Results Count & Mode Toggles -->
    <div class="results-bar">
      <div class="results-count">
        Showing <strong id="visibleCount">410</strong> of <strong id="totalCount">410</strong> Outlets
      </div>
      <div class="view-toggles">
        <button id="viewToggleCards" class="view-btn active" onclick="switchView('cards')">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/></svg>
          <span>Cards</span>
        </button>
        <button id="viewToggleTable" class="view-btn" onclick="switchView('table')">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>
          <span>List</span>
        </button>
        <button id="viewToggleMap" class="view-btn" onclick="switchView('map')">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"/><line x1="8" y1="2" x2="8" y2="18"/><line x1="16" y1="6" x2="16" y2="22"/></svg>
          <span>Map</span>
        </button>
        <button id="viewToggleSites" class="view-btn" onclick="switchView('sites')">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
          <span>Sites</span>
        </button>
      </div>
    </div>

    <!-- VIEW 1: DEALER CARDS -->
    <div id="cardsView" class="dealer-cards-grid">
      <!-- Injected via JavaScript -->
    </div>

    <!-- VIEW 2: TABLE VIEW -->
    <div id="tableView" class="table-container">
      <table class="dir-table">
        <thead>
          <tr>
            <th>ROID</th>
            <th>Outlet Name</th>
            <th>Dealer Mobile</th>
            <th>Dealer Email</th>
            <th>Sales Area</th>
            <th>District</th>
            <th>Sales Officer</th>
            <th>Engg Officer</th>
            <th style="text-align:right;">Actions</th>
          </tr>
        </thead>
        <tbody id="tableBody">
          <!-- Injected via JavaScript -->
        </tbody>
      </table>
    </div>

    <!-- VIEW 3: MAP VIEW -->
    <div id="mapContainer" class="map-container">
      <!-- Floating Top Map Toolbar -->
      <div class="map-top-bar">
        <button id="btnGps" class="map-btn-gps" onclick="toggleGPS(true)" title="Find Nearest BPCL Sites using my GPS">
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polygon points="3 11 22 2 13 21 11 13 3 11"/></svg>
          <span id="gpsBtnText">📍 Nearest Sites</span>
        </button>

        <div style="display:flex; gap:6px;">
          <button class="map-btn-tool" onclick="togglePinColors()" id="btnColorToggle" title="Toggle between Area Colors and BPCL Blue">
            <span>🎨</span>
            <span id="colorToggleText">Area Colors</span>
          </button>
          <button class="map-btn-tool" onclick="resetMapBounds()" title="Fit Territory View">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7"/></svg>
            <span>Fit</span>
          </button>
        </div>
      </div>

      <div id="mapView"></div>

      <!-- Nearest Stations Floating Drawer -->
      <div id="nearestDrawer" class="nearest-drawer" style="display:none;">
        <div class="nearest-header" onclick="toggleDrawer()">
          <div style="flex:1;">
            <div class="nearest-drag-handle"></div>
            <div style="display:flex; align-items:center; justify-content:space-between;">
              <div style="display:flex; align-items:center; gap:6px;">
                <span style="font-size:12.5px; font-weight:800; color:#0f172a;">📍 Nearest BPCL Outlets</span>
                <span id="nearestCountBadge" style="background:#0044a8; color:white; font-size:10px; font-weight:700; padding:1px 6px; border-radius:10px;">5 sites</span>
              </div>
              <span style="font-size:11px; color:#64748b;" id="drawerToggleIcon">▼ Minimize</span>
            </div>
          </div>
        </div>
        <div id="nearestCardsList" class="nearest-cards-container">
          <!-- Injected dynamically -->
        </div>
      </div>
    </div>

    <!-- VIEW 4: SEPARATE MANAGE SITES VIEW -->
    <div id="manageView" class="manage-container">
      <div class="manage-hero">
        <div>
          <h2 style="font-size:18px; font-weight:800; margin-bottom:4px;">Manage Retail Outlets</h2>
          <div style="font-size:12px; color:rgba(255,255,255,0.8);">Add new stations, update numbers, or modify officer assignments</div>
        </div>
        <div class="manage-actions-row">
          <button onclick="openSiteEditModal()" style="background:#10b981; color:white; border:none; padding:8px 14px; border-radius:8px; font-weight:700; font-size:12px; cursor:pointer; display:flex; align-items:center; gap:6px;">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
            <span>+ Add New Site</span>
          </button>
          <button onclick="openQrModal()" style="background:#fdb813; color:#002b66; border:none; padding:8px 12px; border-radius:8px; font-weight:700; font-size:12px; cursor:pointer;">
            📱 Site QR Code
          </button>
          <button onclick="exportCSV()" style="background:rgba(255,255,255,0.15); color:white; border:1px solid rgba(255,255,255,0.3); padding:8px 12px; border-radius:8px; font-weight:600; font-size:12px; cursor:pointer;">
            Export CSV
          </button>
          <button onclick="exportJSONBackup()" style="background:rgba(255,255,255,0.15); color:white; border:1px solid rgba(255,255,255,0.3); padding:8px 12px; border-radius:8px; font-weight:600; font-size:12px; cursor:pointer;">
            Export JSON
          </button>
          <button onclick="confirmResetDefaults()" style="background:rgba(239, 68, 68, 0.2); color:#fca5a5; border:1px solid rgba(239, 68, 68, 0.4); padding:8px 12px; border-radius:8px; font-weight:600; font-size:12px; cursor:pointer;">
            Reset Defaults
          </button>
        </div>
      </div>

      <div id="manageCardsList" style="display:flex; flex-direction:column; gap:10px;">
        <!-- Injected via JavaScript -->
      </div>
    </div>

    <!-- EMPTY STATE -->
    <div id="emptyState" class="empty-state">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/><line x1="11" y1="8" x2="11" y2="14"/><line x1="8" y1="11" x2="14" y2="11"/></svg>
      <h3 style="font-size:15px; font-weight:700; margin-bottom:4px;">No dealers matched your search</h3>
      <p style="font-size:12px; color:var(--slate-500); margin-bottom:14px;">Try searching by town or clear the active filters.</p>
      <button onclick="resetAllFilters()" style="background:var(--bpcl-blue); color:white; border:none; padding:8px 16px; border-radius:8px; font-weight:600; font-size:12px; cursor:pointer;">Reset Filters</button>
    </div>

  </main>

  <!-- BOTTOM MOBILE NAVIGATION BAR -->
  <nav class="bottom-nav">
    <button id="navCards" class="nav-item active" onclick="switchView('cards')">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/></svg>
      <span>Cards</span>
    </button>
    <button id="navTable" class="nav-item" onclick="switchView('table')">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>
      <span>Directory</span>
    </button>
    <button id="navMap" class="nav-item" onclick="switchView('map')">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"/><line x1="8" y1="2" x2="8" y2="18"/><line x1="16" y1="6" x2="16" y2="22"/></svg>
      <span>Map</span>
    </button>
    <button id="navSites" class="nav-item" onclick="switchView('sites')">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
      <span>Sites</span>
    </button>
    <button id="navTeam" class="nav-item" onclick="openCoordinatorModal()">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
      <span>Team</span>
    </button>
  </nav>

  <!-- DEALER DETAIL BOTTOM SHEET / MODAL -->
  <div id="dealerModal" class="modal-overlay" onclick="handleModalOverlayClick(event)">
    <div class="modal-sheet">
      <div class="modal-handle-bar"></div>
      
      <div class="modal-header">
        <div style="display:flex; align-items:center; justify-content:space-between; gap:8px; margin-bottom:6px;">
          <div style="display:flex; align-items:center; gap:6px;">
            <span id="modalRoidTag" class="roid-tag" style="background:var(--bpcl-yellow); color:var(--bpcl-navy);">#258183</span>
            <span id="modalAreaTag" class="badge" style="background:rgba(255,255,255,0.2); color:white;">Desur Retail</span>
          </div>
          <div style="display:flex; align-items:center; gap:8px; flex-shrink:0;">
            <button id="modalEditDirectBtn" onclick="editCurrentDealerFromModal()" style="background:rgba(255,255,255,0.2); border:1px solid rgba(255,255,255,0.4); color:white; padding:4px 10px; border-radius:6px; font-size:11px; font-weight:700; cursor:pointer; display:flex; align-items:center; gap:4px;">
              ✏️ Edit Site
            </button>
            <button class="modal-close-btn" onclick="closeDealerModal()" style="position:static; margin:0; flex-shrink:0;">✕</button>
          </div>
        </div>
        <h2 id="modalName" style="font-size:16px; font-weight:800; line-height:1.3;">UNITED ENERGY AND FUELS</h2>
        <div id="modalDistrict" style="font-size:12px; color:rgba(255,255,255,0.85); margin-top:2px;">Belgaum (Belagavi), Karnataka</div>
      </div>

      <div class="modal-body">
        <!-- GPS Match Banner (shown when opened via Universal Site QR scan) -->
        <div id="modalGpsMatchBanner" style="display:none; background:linear-gradient(135deg,#ecfdf5 0%,#e0f2fe 100%); border:1.5px solid #10b981; border-radius:12px; padding:10px 12px;">
          <div style="display:flex; align-items:center; justify-content:space-between; gap:8px; margin-bottom:4px;">
            <span id="modalMatchStatus" style="font-size:11px; font-weight:800; color:#065f46; background:#d1fae5; padding:2px 8px; border-radius:999px;">✓ Matched via GPS</span>
            <span id="modalMatchAccuracy" style="font-size:10px; color:#475569; font-weight:600;"></span>
          </div>
          <div id="modalMatchCoords" style="font-size:10.5px; color:#334155; font-weight:500;"></div>
          <div id="modalNearbySwitchers" style="display:none; margin-top:8px; padding-top:8px; border-top:1px dashed rgba(16,185,129,0.4);">
            <div style="font-size:10px; font-weight:700; color:#475569; margin-bottom:4px;">Other nearby sites:</div>
            <div id="modalNearbyButtons" style="display:flex; flex-wrap:wrap; gap:5px;"></div>
          </div>
        </div>

        <!-- Big Quick Actions -->
        <div class="modal-quick-actions">
          <a id="modalCallBtn" href="#" class="modal-action-btn" style="background:#059669;">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
            <span>Call Dealer</span>
          </a>
          <a id="modalWaBtn" href="#" target="_blank" class="modal-action-btn" style="background:#25d366;">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/></svg>
            <span>WhatsApp</span>
          </a>
          <a id="modalNavBtn" href="#" target="_blank" class="modal-action-btn" style="background:#0044a8;">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="3 11 22 2 13 21 11 13 3 11"/></svg>
            <span>Navigate</span>
          </a>
        </div>

        <!-- Address, Pincode & Dealer Email -->
        <div class="detail-card">
          <div class="detail-title">Address & Dealer Email</div>
          <div id="modalAddress" style="color:var(--slate-800); margin-bottom:6px; line-height:1.4;">1128/STAR/10 SAMBRA ROAD, BELGAUM</div>
          
          <div id="modalDealerEmailRow" style="margin-bottom:8px; display:flex; align-items:center; gap:6px; font-size:12px;">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="color:var(--bpcl-blue); flex-shrink:0;"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>
            <span style="color:var(--slate-500);">Email:</span>
            <a id="modalDealerEmailLink" href="#" style="color:var(--bpcl-blue); font-weight:700; text-decoration:none;">cc258183@bpclretail.in</a>
          </div>

          <div style="font-size:11px; color:var(--slate-500); display:flex; justify-content:space-between; border-top:1px solid var(--slate-200); padding-top:6px;">
            <span>PIN: <strong id="modalPin" style="color:var(--slate-700)">590016</strong></span>
            <span>Coords: <strong id="modalCoords" style="color:var(--slate-700)">15.8584, 74.5370</strong></span>
          </div>
        </div>

        <!-- Sales Officer & Engineering Officer Grid -->
        <div style="display:grid; grid-template-columns:1fr; gap:10px;">
          
          <!-- Sales Officer Card -->
          <div class="detail-card" style="border-left:4px solid var(--bpcl-blue);">
            <div class="detail-title">Sales Officer</div>
            <div id="modalSoName" style="font-weight:700; font-size:14px; color:var(--slate-900); margin-bottom:4px;">Vinit Atmaram Sakhare</div>
            <div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:8px;">
              <a id="modalSoPhoneLink" href="#" class="link-action" style="font-size:12px;">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
                <span id="modalSoPhone">+91 75069 31431</span>
              </a>
              <a id="modalSoEmailLink" href="#" class="link-action" style="font-size:12px;">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>
                <span>Email SO</span>
              </a>
            </div>
          </div>

          <!-- Engineering Officer Card -->
          <div class="detail-card" style="border-left:4px solid #f97316;">
            <div class="detail-title">Engineering Officer</div>
            <div id="modalEoName" style="font-weight:700; font-size:14px; color:var(--slate-900); margin-bottom:4px;">Bhupesh Bajiya</div>
            <div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:8px;">
              <a id="modalEoPhoneLink" href="#" class="link-action" style="font-size:12px; color:#c2410c;">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
                <span id="modalEoPhone">+91 83021 76151</span>
              </a>
              <a id="modalEoEmailLink" href="#" class="link-action" style="font-size:12px; color:#c2410c;">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>
                <span>Email EO</span>
              </a>
            </div>
          </div>

        </div>

        <!-- Products & Fuel Prices -->
        <div class="detail-card">
          <div class="detail-title">Fuel Products & Prices</div>
          <div id="modalPrices" style="display:flex; flex-wrap:wrap; gap:8px;">
            <!-- Rendered via JS -->
          </div>
        </div>

        <!-- Facilities & Amenities -->
        <div class="detail-card">
          <div class="detail-title">Customer Amenities</div>
          <div id="modalAmenities" class="amenities-grid">
            <!-- Rendered via JS -->
          </div>
        </div>

        <!-- Share & Copy Button with Robust Fallback -->
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-top:4px;">
          <button onclick="shareDealerOnWhatsApp()" style="background:#25d366; color:white; border:none; border-radius:10px; padding:10px; font-weight:700; font-size:12px; cursor:pointer; display:flex; align-items:center; justify-content:center; gap:6px;">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/></svg>
            <span>Share on WhatsApp</span>
          </button>
          <button id="copyCardBtn" onclick="copyDealerCard()" style="background:var(--slate-200); color:var(--slate-800); border:1.5px solid transparent; border-radius:10px; padding:10px; font-weight:700; font-size:12px; cursor:pointer; display:flex; align-items:center; justify-content:center; gap:6px; transition: all 0.2s;">
            <svg id="copyIcon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
            <span id="copyBtnLabel">Copy Card</span>
          </button>
        </div>

        <div id="modalWebLinkRow" style="text-align:center; padding-top:4px;">
          <a id="modalWebLink" href="#" target="_blank" style="color:var(--bpcl-blue); font-size:12px; font-weight:600; text-decoration:none;">View on BPCL Official Website →</a>
        </div>

      </div>
    </div>
  </div>

  <!-- ADD / EDIT SITE MODAL FORM -->
  <div id="siteEditModal" class="modal-overlay" onclick="handleModalOverlayClick(event)">
    <div class="modal-sheet" style="max-height:92vh;">
      <div class="modal-handle-bar"></div>
      <div class="modal-header">
        <button class="modal-close-btn" onclick="closeSiteEditModal()">✕</button>
        <h2 id="siteEditTitle" style="font-size:16px; font-weight:800;">Add New Retail Outlet</h2>
        <div style="font-size:12px; color:rgba(255,255,255,0.85);">Belgaum Territory Database</div>
      </div>
      <div class="modal-body">
        
        <form id="siteForm" onsubmit="handleSaveSite(event)" style="display:flex; flex-direction:column; gap:12px;">
          <input type="hidden" id="formMode" value="add">
          
          <div class="form-row two-col">
            <div class="form-group">
              <label>RO ID (Outlet Code) *</label>
              <input type="number" id="formRoid" class="form-control" placeholder="e.g. 258183" required>
            </div>
            <div class="form-group">
              <label>Sales Area *</label>
              <select id="formArea" class="form-control" onchange="handleFormAreaChange(this.value)" required>
                <option value="Desur Retail">Desur Retail</option>
                <option value="Desur 2 Retail">Desur 2 Retail</option>
                <option value="Haveri Retail">Haveri Retail</option>
                <option value="Bagalkot-retail">Bagalkot-retail</option>
                <option value="Dharwad Retail">Dharwad Retail</option>
              </select>
            </div>
          </div>

          <div class="form-group">
            <label>Retail Outlet Name *</label>
            <input type="text" id="formName" class="form-control" placeholder="e.g. SHRI SHANKAR FUELS" required>
          </div>

          <div class="form-row two-col">
            <div class="form-group">
              <label>Dealer Mobile Number</label>
              <input type="tel" id="formPhone" class="form-control" placeholder="e.g. 9844085949">
            </div>
            <div class="form-group">
              <label>Dealer Email (@bpclretail.in)</label>
              <input type="email" id="formEmail" class="form-control" placeholder="e.g. cc258183@bpclretail.in">
            </div>
          </div>

          <div class="form-row two-col">
            <div class="form-group">
              <label>District</label>
              <select id="formDist" class="form-control">
                <option value="Belgaum (Belagavi)">Belgaum (Belagavi)</option>
                <option value="Dharwad">Dharwad</option>
                <option value="Bagalkot">Bagalkot</option>
                <option value="Haveri">Haveri</option>
                <option value="Gadag">Gadag</option>
              </select>
            </div>
            <div class="form-group">
              <label>Pincode</label>
              <input type="text" id="formPin" class="form-control" placeholder="e.g. 590016" maxlength="6">
            </div>
          </div>

          <div class="form-group">
            <label>Full Address / Landmark</label>
            <input type="text" id="formAddr" class="form-control" placeholder="Street, Highway, or Town">
          </div>

          <!-- GPS Coordinates -->
          <div class="form-group" style="background:#f8fafc; border:1px solid var(--slate-200); border-radius:8px; padding:8px 10px;">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
              <label style="margin:0;">GPS Location (Latitude & Longitude)</label>
              <button type="button" onclick="getCurrentGPS()" style="background:var(--bpcl-light-blue); color:var(--bpcl-blue); border:none; border-radius:6px; padding:3px 8px; font-size:11px; font-weight:700; cursor:pointer;">
                📍 Use Device GPS
              </button>
            </div>
            <div class="form-row two-col">
              <input type="number" step="any" id="formLat" class="form-control" placeholder="Latitude (e.g. 15.8584)">
              <input type="number" step="any" id="formLng" class="form-control" placeholder="Longitude (e.g. 74.5371)">
            </div>
          </div>

          <!-- Assigned Officers -->
          <div style="background:#eff6ff; border:1px solid #bfdbfe; border-radius:8px; padding:10px; display:flex; flex-direction:column; gap:8px;">
            <div style="font-size:11px; font-weight:800; color:var(--bpcl-blue); text-transform:uppercase;">Assigned Officers (Auto-filled by Area)</div>
            
            <div class="form-row two-col">
              <div class="form-group">
                <label>Sales Officer Name</label>
                <input type="text" id="formSoName" class="form-control">
              </div>
              <div class="form-group">
                <label>Sales Officer Phone</label>
                <input type="tel" id="formSoPhone" class="form-control">
              </div>
            </div>

            <div class="form-row two-col">
              <div class="form-group">
                <label>Engg Officer Name</label>
                <input type="text" id="formEoName" class="form-control">
              </div>
              <div class="form-group">
                <label>Engg Officer Phone</label>
                <input type="tel" id="formEoPhone" class="form-control">
              </div>
            </div>
          </div>

          <!-- Products & Prices -->
          <div class="form-row two-col">
            <div class="form-group">
              <label>HSD Price (₹)</label>
              <input type="number" step="0.01" id="formPriceHsd" class="form-control" value="98.72">
            </div>
            <div class="form-group">
              <label>EBMS Price (₹)</label>
              <input type="number" step="0.01" id="formPriceEbms" class="form-control" value="110.77">
            </div>
          </div>

          <!-- Amenities Checklist -->
          <div class="form-group">
            <label>Features & Amenities</label>
            <div class="checkbox-pills-wrap">
              <label class="check-pill"><input type="checkbox" id="formAmen247"> 🕒 24x7</label>
              <label class="check-pill"><input type="checkbox" id="formAmenPfs"> ⭐ Pure For Sure</label>
              <label class="check-pill"><input type="checkbox" id="formAmenEv"> ⚡ EV Hub</label>
              <label class="check-pill"><input type="checkbox" id="formAmenToilet"> 🚻 Restroom</label>
              <label class="check-pill"><input type="checkbox" id="formAmenAir"> 💨 Air Gauge</label>
              <label class="check-pill"><input type="checkbox" id="formAmenNitrogen"> 🧪 Nitrogen</label>
              <label class="check-pill"><input type="checkbox" id="formAmenMak"> 🛢️ MAK Lubes</label>
              <label class="check-pill"><input type="checkbox" id="formAmenWater"> 💧 Free Water</label>
              <label class="check-pill"><input type="checkbox" id="formAmenUpi"> 📱 UPI</label>
              <label class="check-pill"><input type="checkbox" id="formAmenCard"> 💳 Cards</label>
              <label class="check-pill"><input type="checkbox" id="formAmenFleet"> 🚛 SmartFleet</label>
            </div>
          </div>

          <div style="display:flex; gap:8px; margin-top:8px;">
            <button type="button" onclick="closeSiteEditModal()" style="flex:1; height:42px; background:var(--slate-100); border:1px solid var(--slate-300); border-radius:10px; font-weight:700; font-size:13px; cursor:pointer;">Cancel</button>
            <button type="submit" style="flex:2; height:42px; background:var(--bpcl-blue); color:white; border:none; border-radius:10px; font-weight:700; font-size:13px; cursor:pointer;">Save Site</button>
          </div>
        </form>

      </div>
    </div>
  </div>

  <!-- PWA INSTALL POPUP MODAL (WITH OFFICIAL BPCL LOGO) -->
  <div id="installModal" class="modal-overlay" onclick="handleModalOverlayClick(event)">
    <div class="modal-sheet" style="max-width:440px;">
      <div class="modal-handle-bar"></div>
      <div class="install-modal-content">
        <div class="install-logo-wrap">
          {bpcl_svg_content}
        </div>
        <div>
          <h2 style="font-size:18px; font-weight:800; color:var(--slate-900);">Install BPCL App</h2>
          <div style="font-size:13px; color:var(--slate-500); margin-top:3px;">Belgaum Territory Portal</div>
        </div>

        <p style="font-size:13px; color:var(--slate-600); line-height:1.4;">
          Install this directory to your phone's home screen for lightning-fast, 100% offline access to all dealer contacts and officers.
        </p>

        <div class="install-perks">
          <div style="display:flex; align-items:center; gap:8px;">
            <span style="font-size:16px;">⚡</span>
            <span><strong>Works 100% Offline:</strong> Full access without internet</span>
          </div>
          <div style="display:flex; align-items:center; gap:8px;">
            <span style="font-size:16px;">📞</span>
            <span><strong>Instant 1-Tap Calling:</strong> Call dealers & officers directly</span>
          </div>
          <div style="display:flex; align-items:center; gap:8px;">
            <span style="font-size:16px;">📍</span>
            <span><strong>GPS Directions:</strong> Navigate straight to any pump</span>
          </div>
        </div>

        <!-- Android / Desktop Install Action -->
        <div id="androidInstallBox" style="width:100%; display:flex; flex-direction:column; gap:8px;">
          <button onclick="executePWAInstall()" style="width:100%; height:44px; background:linear-gradient(135deg, var(--bpcl-navy), var(--bpcl-blue)); color:white; border:none; border-radius:10px; font-weight:700; font-size:14px; cursor:pointer; display:flex; align-items:center; justify-content:center; gap:8px; box-shadow:0 4px 12px rgba(0, 43, 102, 0.25);">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
            <span>Install App on Device</span>
          </button>
          <button onclick="dismissInstallModal()" style="background:none; border:none; color:var(--slate-500); font-size:12px; font-weight:600; padding:6px; cursor:pointer;">
            Continue in Browser
          </button>
        </div>

        <!-- iOS Safari Instructions -->
        <div id="iosInstallBox" style="width:100%; display:none; flex-direction:column; gap:8px;">
          <div style="background:#f1f5f9; border-radius:10px; padding:10px; font-size:12px; color:var(--slate-700); text-align:left;">
            <div style="margin-bottom:6px;"><strong>To install on iPhone / iPad:</strong></div>
            <div style="display:flex; align-items:center; gap:6px; margin-bottom:4px;">
              <span>1. Tap the <strong>Share</strong> button</span>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8"/><polyline points="16 6 12 2 8 6"/><line x1="12" y1="2" x2="12" y2="15"/></svg>
              <span>at the bottom</span>
            </div>
            <div>2. Scroll down & tap <strong>"Add to Home Screen" ⊕</strong></div>
          </div>
          <button onclick="dismissInstallModal()" style="width:100%; height:40px; background:var(--bpcl-blue); color:white; border:none; border-radius:10px; font-weight:700; font-size:13px; cursor:pointer;">
            Got it
          </button>
        </div>

      </div>
    </div>
  </div>

  <!-- ADVANCED FILTER MODAL -->
  <div id="filterModal" class="modal-overlay" onclick="handleModalOverlayClick(event)">
    <div class="modal-sheet" style="max-height:85vh;">
      <div class="modal-handle-bar"></div>
      <div class="modal-header">
        <button class="modal-close-btn" onclick="closeFilterModal()">✕</button>
        <h2 style="font-size:16px; font-weight:800;">Filter Retail Outlets</h2>
        <div style="font-size:12px; color:rgba(255,255,255,0.8);">Select territory parameters</div>
      </div>
      <div class="modal-body">
        <div class="form-group">
          <label>Sales Area</label>
          <select id="modalFilterArea" class="form-control" onchange="applyModalFilters()">
            <option value="">All Sales Areas</option>
            <option value="Desur Retail">Desur Retail</option>
            <option value="Haveri Retail">Haveri Retail</option>
            <option value="Bagalkot-retail">Bagalkot-retail</option>
            <option value="Dharwad Retail">Dharwad Retail</option>
            <option value="Desur 2 Retail">Desur 2 Retail</option>
          </select>
        </div>

        <div class="form-group">
          <label>District</label>
          <select id="modalFilterDistrict" class="form-control" onchange="applyModalFilters()">
            <option value="">All Districts</option>
            <option value="Belgaum (Belagavi)">Belgaum / Belagavi</option>
            <option value="Dharwad">Dharwad</option>
            <option value="Bagalkot">Bagalkot</option>
            <option value="Haveri">Haveri</option>
            <option value="Gadag">Gadag</option>
          </select>
        </div>

        <div class="form-group">
          <label>Sales Officer</label>
          <select id="modalFilterOfficer" class="form-control" onchange="applyModalFilters()">
            <option value="">All Sales Officers</option>
            <option value="Vinit Atmaram Sakhare">Vinit Atmaram Sakhare (Desur)</option>
            <option value="Doreswamy D">Doreswamy D (Desur 2)</option>
            <option value="Muthukumar M">Muthukumar M (Haveri)</option>
            <option value="Spandan J Patkar">Spandan J Patkar (Bagalkot)</option>
            <option value="Saigiridhar K">Saigiridhar K (Dharwad)</option>
          </select>
        </div>

        <div class="form-group">
          <label>Engineering Officer</label>
          <select id="modalFilterEngg" class="form-control" onchange="applyModalFilters()">
            <option value="">All Engineering Officers</option>
            <option value="Bhupesh Bajiya">Bhupesh Bajiya</option>
            <option value="Vasa Nagamallik">Vasa Nagamallik</option>
            <option value="Sourabh Paul">Sourabh Paul</option>
          </select>
        </div>

        <div style="display:flex; gap:8px; margin-top:12px;">
          <button onclick="resetAllFilters(); closeFilterModal();" style="flex:1; height:42px; background:var(--slate-100); border:1px solid var(--slate-300); border-radius:10px; font-weight:700; font-size:13px; cursor:pointer;">Reset All</button>
          <button onclick="closeFilterModal()" style="flex:2; height:42px; background:var(--bpcl-blue); color:white; border:none; border-radius:10px; font-weight:700; font-size:13px; cursor:pointer;">View Results</button>
        </div>
      </div>
    </div>
  </div>

  <!-- TERRITORY TEAM DIRECTORY MODAL -->
  <div id="coordinatorModal" class="modal-overlay" onclick="handleModalOverlayClick(event)">
    <div class="modal-sheet" style="max-height:85vh;">
      <div class="modal-handle-bar"></div>
      <div class="modal-header">
        <button class="modal-close-btn" onclick="closeCoordinatorModal()">✕</button>
        <h2 style="font-size:16px; font-weight:800;">Belgaum Territory Leadership</h2>
        <div style="font-size:12px; color:rgba(255,255,255,0.85);">Management, Sales & Engineering Personnel</div>
      </div>
      <div class="modal-body">
        
        <!-- Territory Manager Card -->
        <div class="detail-card" style="border-left:4px solid var(--bpcl-blue); background:#eff6ff;">
          <div class="detail-title" style="color:var(--bpcl-blue);">Territory Manager (Head of Territory)</div>
          <div style="font-size:15px; font-weight:800; color:var(--slate-900);">NEERAJ JAIN</div>
          <div style="font-size:12px; color:var(--slate-500); margin-bottom:10px;">Territory Manager (Retail), Belgaum</div>
          <div style="display:flex; gap:8px;">
            <a href="tel:9414047253" class="btn-action btn-call" style="flex:1;">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
              <span>+91 94140 47253</span>
            </a>
            <a href="mailto:neerajjain@bharatpetroleum.in" class="btn-action btn-icon-only" style="width:42px;" title="Email TM">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>
            </a>
          </div>
        </div>

        <!-- Territory Coordinator Card -->
        <div class="detail-card" style="border-left:4px solid #10b981; background:#f0fdf4;">
          <div class="detail-title" style="color:#059669;">Territory Coordinator</div>
          <div style="font-size:15px; font-weight:800; color:var(--slate-900);">ROHIT GANGWAR</div>
          <div style="font-size:12px; color:var(--slate-500); margin-bottom:10px;">Territory Operations & Coordination</div>
          <div style="display:flex; gap:8px;">
            <a href="tel:9909022880" class="btn-action btn-call" style="flex:1;">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
              <span>+91 99090 22880</span>
            </a>
            <a href="mailto:rohitgangwar@bharatpetroleum.in" class="btn-action btn-icon-only" style="width:42px;" title="Email TC">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>
            </a>
          </div>
        </div>

        <!-- Sales Officers List -->
        <div class="detail-card">
          <div class="detail-title">Sales Officers (5 Sales Areas)</div>
          <div style="display:flex; flex-direction:column; gap:8px;">
            <div style="display:flex; justify-content:space-between; align-items:center; font-size:12px;">
              <div><strong>Vinit Atmaram Sakhare</strong><div style="color:var(--slate-500); font-size:11px;">Desur Retail (92 ROs)</div></div>
              <div style="display:flex; gap:6px;">
                <a href="tel:7506931431" style="color:var(--bpcl-blue); font-weight:700; text-decoration:none;">75069 31431</a>
                <a href="mailto:vinitsakhare@bharatpetroleum.in" style="color:var(--bpcl-blue); text-decoration:none;">✉</a>
              </div>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center; font-size:12px;">
              <div><strong>Doreswamy D</strong><div style="color:var(--slate-500); font-size:11px;">Desur 2 Retail (73 ROs)</div></div>
              <div style="display:flex; gap:6px;">
                <a href="tel:9742367758" style="color:var(--bpcl-blue); font-weight:700; text-decoration:none;">97423 67758</a>
                <a href="mailto:doreswamyd@bharatpetroleum.in" style="color:var(--bpcl-blue); text-decoration:none;">✉</a>
              </div>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center; font-size:12px;">
              <div><strong>Muthukumar M</strong><div style="color:var(--slate-500); font-size:11px;">Haveri Retail (89 ROs)</div></div>
              <div style="display:flex; gap:6px;">
                <a href="tel:9342865187" style="color:var(--bpcl-blue); font-weight:700; text-decoration:none;">93428 65187</a>
                <a href="mailto:muthukumarm@bharatpetroleum.in" style="color:var(--bpcl-blue); text-decoration:none;">✉</a>
              </div>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center; font-size:12px;">
              <div><strong>Spandan J Patkar</strong><div style="color:var(--slate-500); font-size:11px;">Bagalkot Retail (83 ROs)</div></div>
              <div style="display:flex; gap:6px;">
                <a href="tel:8308955566" style="color:var(--bpcl-blue); font-weight:700; text-decoration:none;">83089 55566</a>
                <a href="mailto:spandanjpatkar@bharatpetroleum.in" style="color:var(--bpcl-blue); text-decoration:none;">✉</a>
              </div>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center; font-size:12px;">
              <div><strong>Saigiridhar K</strong><div style="color:var(--slate-500); font-size:11px;">Dharwad Retail (73 ROs)</div></div>
              <div style="display:flex; gap:6px;">
                <a href="tel:9894249127" style="color:var(--bpcl-blue); font-weight:700; text-decoration:none;">98942 49127</a>
                <a href="mailto:saigiridhark@bharatpetroleum.in" style="color:var(--bpcl-blue); text-decoration:none;">✉</a>
              </div>
            </div>
          </div>
        </div>

        <!-- Engineering Officers List -->
        <div class="detail-card">
          <div class="detail-title" style="color:#c2410c;">Engineering Officers (3 Officers)</div>
          <div style="display:flex; flex-direction:column; gap:8px;">
            <div style="display:flex; justify-content:space-between; align-items:center; font-size:12px;">
              <div><strong>Bhupesh Bajiya</strong><div style="color:var(--slate-500); font-size:11px;">162 Outlets</div></div>
              <div style="display:flex; gap:6px;">
                <a href="tel:8302176151" style="color:#c2410c; font-weight:700; text-decoration:none;">83021 76151</a>
                <a href="mailto:bhupeshkumarbaj@bharatpetroleum.in" style="color:var(--bpcl-blue); text-decoration:none;">✉</a>
              </div>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center; font-size:12px;">
              <div><strong>Vasa Nagamallik</strong><div style="color:var(--slate-500); font-size:11px;">140 Outlets</div></div>
              <div style="display:flex; gap:6px;">
                <a href="tel:9494683400" style="color:#c2410c; font-weight:700; text-decoration:none;">94946 83400</a>
                <a href="mailto:vasanagamallik@bharatpetroleum.in" style="color:var(--bpcl-blue); text-decoration:none;">✉</a>
              </div>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center; font-size:12px;">
              <div><strong>Sourabh Paul</strong><div style="color:var(--slate-500); font-size:11px;">108 Outlets</div></div>
              <div style="display:flex; gap:6px;">
                <a href="tel:9537665589" style="color:#c2410c; font-weight:700; text-decoration:none;">95376 65589</a>
                <a href="mailto:sourabhpaul@bharatpetroleum.in" style="color:var(--bpcl-blue); text-decoration:none;">✉</a>
              </div>
            </div>
          </div>
        </div>

      </div>
    </div>
  </div>

  <!-- UNIVERSAL SITE QR CODE MODAL -->
  <div id="qrModal" class="modal-overlay" onclick="if(event.target===this) closeQrModal()">
    <div class="modal-sheet" style="max-width:460px;">
      <div class="modal-handle-bar"></div>
      <div class="modal-header" style="display:flex; align-items:center; justify-content:space-between;">
        <div>
          <h2 style="font-size:16px; font-weight:800;">Universal Site Locator QR</h2>
          <div style="font-size:11.5px; color:rgba(255,255,255,0.85);">One QR for all 410+ outlets • Auto-matches GPS Lat/Long</div>
        </div>
        <button class="modal-close-btn" onclick="closeQrModal()" style="position:static; margin:0;">✕</button>
      </div>
      <div class="modal-body" style="align-items:center; text-align:center;">
        <img id="qrCardPreviewImg" src="data:image/png;base64,{SITE_QR_CARD_B64}" alt="BPCL Universal Site Locator QR Code" style="width:100%; max-width:310px; border-radius:14px; border:1px solid var(--slate-200); box-shadow:0 6px 20px rgba(0,43,102,0.12);" />

        <div style="font-size:11px; color:var(--slate-600); background:var(--slate-50); border:1px solid var(--slate-200); border-radius:8px; padding:8px 10px; width:100%; word-break:break-all;">
          <strong>Scan URL:</strong> <span id="qrScanUrlText">{SITE_QR_URL}</span>
        </div>

        <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px; width:100%;">
          <button onclick="downloadQrImage()" style="background:#0044a8; color:white; border:none; padding:10px 12px; border-radius:10px; font-size:12px; font-weight:700; cursor:pointer;">⬇ Download QR</button>
          <button onclick="printQrCard()" style="background:#0f172a; color:white; border:none; padding:10px 12px; border-radius:10px; font-size:12px; font-weight:700; cursor:pointer;">🖨 Print QR</button>
          <button onclick="copyQrLink()" style="background:#f1f5f9; color:#0f172a; border:1px solid #cbd5e1; padding:10px 12px; border-radius:10px; font-size:12px; font-weight:700; cursor:pointer;">📋 Copy Link</button>
          <button onclick="closeQrModal(); startSiteQrAutoMatch();" style="background:#059669; color:white; border:none; padding:10px 12px; border-radius:10px; font-size:12px; font-weight:700; cursor:pointer;">📍 Match My Site</button>
        </div>
      </div>
    </div>
  </div>

  <!-- GPS SITE MATCHING OVERLAY (AUTO-SHOWN ON ?scan=1) -->
  <div id="qrScanOverlay" style="display:none; position:fixed; inset:0; background:rgba(0,31,77,0.88); backdrop-filter:blur(6px); z-index:9999; align-items:center; justify-content:center; padding:20px;">
    <div style="background:white; border-radius:20px; padding:26px 22px; max-width:340px; width:100%; text-align:center; box-shadow:0 20px 50px rgba(0,0,0,0.35);">
      <div id="qrScanSpinner" style="width:64px; height:64px; margin:0 auto 14px; border-radius:50%; background:#e0f2fe; display:flex; align-items:center; justify-content:center; position:relative;">
        <div class="gps-pulse" style="width:64px; height:64px;"></div>
        <span style="font-size:26px; position:relative; z-index:2;">📍</span>
      </div>
      <h3 id="qrScanTitle" style="font-size:16px; font-weight:800; color:#0f172a; margin-bottom:6px;">Locating Your BPCL Site...</h3>
      <p id="qrScanDesc" style="font-size:12.5px; color:#64748b; line-height:1.45; margin-bottom:16px;">Please allow GPS location access so we can match your coordinates to the exact retail outlet.</p>
      <div id="qrScanActions" style="display:none; flex-direction:column; gap:8px;">
        <button onclick="startSiteQrAutoMatch()" style="background:#0044a8; color:white; border:none; padding:10px 14px; border-radius:10px; font-size:13px; font-weight:700; cursor:pointer;">↻ Retry GPS Match</button>
        <button onclick="dismissQrScanOverlay()" style="background:#f1f5f9; color:#334155; border:1px solid #cbd5e1; padding:9px 14px; border-radius:10px; font-size:12px; font-weight:600; cursor:pointer;">Browse All Outlets</button>
      </div>
      <button id="qrScanCancelBtn" onclick="dismissQrScanOverlay()" style="background:none; border:none; color:#94a3b8; font-size:12px; font-weight:600; cursor:pointer; padding:4px 8px;">Cancel</button>
    </div>
  </div>

  <!-- TOAST MESSAGE -->
  <div id="toast" class="toast-msg">
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
    <span id="toastText">Card copied to clipboard!</span>
  </div>

  <!-- EMBEDDED DATASET & APPLICATION SCRIPT -->
  <script>
    const BASE_DEALERS_DATA = {dealers_json};
    const STORAGE_KEY = 'bpcl_dealers_custom_v2';
    
    // Active dealers in memory
    let DEALERS_DATA = [];

    // Officer defaults mapping for new/edited sites
    const OFFICER_DEFAULTS = {{
      'Desur Retail': {{
        so: {{ name: 'Vinit Atmaram Sakhare', phone: '7506931431', phone_disp: '+91 75069 31431', email: 'vinitsakhare@bharatpetroleum.in' }},
        eo: {{ name: 'Vasa Nagamallik', phone: '9494683400', phone_disp: '+91 94946 83400', email: 'vasanagamallik@bharatpetroleum.in' }}
      }},
      'Desur 2 Retail': {{
        so: {{ name: 'Doreswamy D', phone: '9742367758', phone_disp: '+91 97423 67758', email: 'doreswamyd@bharatpetroleum.in' }},
        eo: {{ name: 'Bhupesh Bajiya', phone: '8302176151', phone_disp: '+91 83021 76151', email: 'bhupeshkumarbaj@bharatpetroleum.in' }}
      }},
      'Haveri Retail': {{
        so: {{ name: 'Muthukumar M', phone: '9342865187', phone_disp: '+91 93428 65187', email: 'muthukumarm@bharatpetroleum.in' }},
        eo: {{ name: 'Sourabh Paul', phone: '9434465636', phone_disp: '+91 94344 65636', email: 'sourabhpaul@bharatpetroleum.in' }}
      }},
      'Bagalkot-retail': {{
        so: {{ name: 'Spandan J Patkar', phone: '8308955566', phone_disp: '+91 83089 55566', email: 'spandanjpatkar@bharatpetroleum.in' }},
        eo: {{ name: 'Bhupesh Bajiya', phone: '8302176151', phone_disp: '+91 83021 76151', email: 'bhupeshkumarbaj@bharatpetroleum.in' }}
      }},
      'Dharwad Retail': {{
        so: {{ name: 'Saigiridhar K', phone: '9894249127', phone_disp: '+91 98942 49127', email: 'saigiridhark@bharatpetroleum.in' }},
        eo: {{ name: 'Vasa Nagamallik', phone: '9494683400', phone_disp: '+91 94946 83400', email: 'vasanagamallik@bharatpetroleum.in' }}
      }}
    }};

    // Load persistent dataset from localStorage or fallback to baseline
    function initPersistentData() {{
      const localData = localStorage.getItem(STORAGE_KEY);
      if (localData) {{
        try {{
          DEALERS_DATA = JSON.parse(localData);
        }} catch(e) {{
          console.warn('Could not parse localStorage, loading baseline:', e);
          DEALERS_DATA = [...BASE_DEALERS_DATA];
        }}
      }} else {{
        DEALERS_DATA = [...BASE_DEALERS_DATA];
      }}
      updateAreaCounts();
    }}

    function saveState() {{
      try {{
        localStorage.setItem(STORAGE_KEY, JSON.stringify(DEALERS_DATA));
      }} catch(e) {{
        console.error('Error saving to localStorage:', e);
      }}
      updateAreaCounts();
      applyFilters();
    }}

    function updateAreaCounts() {{
      const total = DEALERS_DATA.length;
      document.getElementById('totalCount').textContent = total;
      document.getElementById('headerTotalCount').textContent = total;
      document.getElementById('countAreaAll').textContent = total;
      
      const counts = {{
        'Desur Retail': 0,
        'Desur 2 Retail': 0,
        'Haveri Retail': 0,
        'Bagalkot-retail': 0,
        'Dharwad Retail': 0
      }};
      DEALERS_DATA.forEach(d => {{
        if (counts[d.area] !== undefined) counts[d.area]++;
      }});
      
      const elDesur = document.getElementById('countAreaDesur');
      if (elDesur) elDesur.textContent = counts['Desur Retail'];
      const elDesur2 = document.getElementById('countAreaDesur2');
      if (elDesur2) elDesur2.textContent = counts['Desur 2 Retail'];
      const elHaveri = document.getElementById('countAreaHaveri');
      if (elHaveri) elHaveri.textContent = counts['Haveri Retail'];
      const elBagalkot = document.getElementById('countAreaBagalkot');
      if (elBagalkot) elBagalkot.textContent = counts['Bagalkot-retail'];
      const elDharwad = document.getElementById('countAreaDharwad');
      if (elDharwad) elDharwad.textContent = counts['Dharwad Retail'];
    }}

    // Application state
    let filteredDealers = [];
    let currentView = 'cards';
    let activeSalesArea = '';
    let activeDistrict = '';
    let activeOfficer = '';
    let activeEngg = '';
    let activePills = {{
      is_24x7: false,
      is_pfs: false,
      has_ev: false,
      has_toilet: false,
      has_air: false
    }};
    let currentModalDealer = null;
    let mapInstance = null;
    let mapMarkersLayer = null;

    // Retina Fuel Station Pin Icons (Base64)
    const PIN_BLUE = "data:image/png;base64,{PIN_BLUE_B64}";
    const PIN_ICONS = {{
      'default': "data:image/png;base64,{PIN_BLUE_B64}",
      'Desur Retail': "data:image/png;base64,{PIN_BLUE_B64}",
      'Desur 2 Retail': "data:image/png;base64,{PIN_INDIGO_B64}",
      'Bagalkot-retail': "data:image/png;base64,{PIN_ORANGE_B64}",
      'Haveri Retail': "data:image/png;base64,{PIN_GREEN_B64}",
      'Dharwad Retail': "data:image/png;base64,{PIN_PURPLE_B64}",
      'Unassigned': "data:image/png;base64,{PIN_BLUE_B64}"
    }};

    let colorByArea = true;
    let userLocation = null;
    let userGpsMarker = null;
    let userGpsCircle = null;
    let nearestConnectorLine = null;
    let markerRegistry = {{}};
    let sortByDistanceActive = false;

    // Area pin colors
    const areaColors = {{
      'Desur Retail': '#2563eb',
      'Desur 2 Retail': '#4f46e5',
      'Haveri Retail': '#059669',
      'Bagalkot-retail': '#d97706',
      'Dharwad Retail': '#9333ea',
      'Unassigned': '#64748b'
    }};

    // Initialize on load
    document.addEventListener('DOMContentLoaded', () => {{
      initPersistentData();
      filteredDealers = [...DEALERS_DATA];
      renderCards();
      setupSearch();
      setupPWA();

      // Auto-match GPS & open site details when scanned from the Universal Site QR Code
      const params = new URLSearchParams(window.location.search);
      if (params.get('scan') === '1' || params.get('qr') === '1' || params.get('locate') === '1') {{
        setTimeout(() => startSiteQrAutoMatch(), 350);
      }}
    }});

    function setupSearch() {{
      const input = document.getElementById('searchInput');
      const clearBtn = document.getElementById('clearSearchBtn');

      input.addEventListener('input', () => {{
        if (input.value.trim().length > 0) {{
          clearBtn.style.display = 'flex';
        }} else {{
          clearBtn.style.display = 'none';
        }}
        applyFilters();
      }});
    }}

    function clearSearch() {{
      const input = document.getElementById('searchInput');
      input.value = '';
      document.getElementById('clearSearchBtn').style.display = 'none';
      applyFilters();
    }}

    function setSalesAreaFilter(area) {{
      activeSalesArea = area;
      const chips = [
        {{ id: 'chip-area-all', area: '' }},
        {{ id: 'chip-area-desur', area: 'Desur Retail' }},
        {{ id: 'chip-area-desur2', area: 'Desur 2 Retail' }},
        {{ id: 'chip-area-haveri', area: 'Haveri Retail' }},
        {{ id: 'chip-area-bagalkot', area: 'Bagalkot-retail' }},
        {{ id: 'chip-area-dharwad', area: 'Dharwad Retail' }},
      ];
      chips.forEach(c => {{
        const el = document.getElementById(c.id);
        if (el) {{
          if (c.area === area) el.classList.add('active');
          else el.classList.remove('active');
        }}
      }});
      const modalSelect = document.getElementById('modalFilterArea');
      if (modalSelect) modalSelect.value = area;
      applyFilters();
    }}

    function togglePill(pillKey) {{
      activePills[pillKey] = !activePills[pillKey];
      const pillMap = {{
        is_24x7: 'chip-pill-247',
        is_pfs: 'chip-pill-pfs',
        has_ev: 'chip-pill-ev',
        has_toilet: 'chip-pill-toilet',
        has_air: 'chip-pill-air'
      }};
      const el = document.getElementById(pillMap[pillKey]);
      if (el) {{
        if (activePills[pillKey]) el.classList.add('active');
        else el.classList.remove('active');
      }}
      applyFilters();
    }}

    function applyFilters() {{
      const query = document.getElementById('searchInput').value.trim().toLowerCase();

      filteredDealers = DEALERS_DATA.filter(d => {{
        if (activeSalesArea && d.area !== activeSalesArea) return false;
        if (activeDistrict && d.dist !== activeDistrict) return false;
        if (activeOfficer && d.so.name !== activeOfficer) return false;
        if (activeEngg && d.eo.name !== activeEngg) return false;

        if (activePills.is_24x7 && !d.amen.is_24x7) return false;
        if (activePills.is_pfs && !d.amen.is_pfs) return false;
        if (activePills.has_ev && !d.amen.has_ev) return false;
        if (activePills.has_toilet && !d.amen.has_toilet) return false;
        if (activePills.has_air && !d.amen.has_air) return false;

        if (query) {{
          const idMatch = String(d.id).includes(query);
          const nameMatch = (d.name || '').toLowerCase().includes(query);
          const addrMatch = (d.addr || '').toLowerCase().includes(query);
          const distMatch = (d.dist || '').toLowerCase().includes(query);
          const emailMatch = (d.email || '').toLowerCase().includes(query);
          const soMatch = (d.so.name || '').toLowerCase().includes(query);
          const eoMatch = (d.eo.name || '').toLowerCase().includes(query);
          const phoneMatch = (d.phone || '').includes(query);
          return idMatch || nameMatch || addrMatch || distMatch || emailMatch || soMatch || eoMatch || phoneMatch;
        }}

        return true;
      }});

      if (sortByDistanceActive && userLocation) {{
        filteredDealers.sort((a, b) => (a._distKm != null ? a._distKm : 999999) - (b._distKm != null ? b._distKm : 999999));
      }}

      document.getElementById('visibleCount').textContent = filteredDealers.length;

      const emptyState = document.getElementById('emptyState');
      const cardsView = document.getElementById('cardsView');
      const tableView = document.getElementById('tableView');
      const mapContainer = document.getElementById('mapContainer');
      const manageView = document.getElementById('manageView');

      if (filteredDealers.length === 0) {{
        emptyState.style.display = 'block';
        cardsView.style.display = 'none';
        tableView.style.display = 'none';
        mapContainer.style.display = 'none';
        manageView.style.display = 'none';
      }} else {{
        emptyState.style.display = 'none';
        if (currentView === 'cards') {{
          cardsView.style.display = 'grid';
          tableView.style.display = 'none';
          mapContainer.style.display = 'none';
          manageView.style.display = 'none';
          renderCards();
        }} else if (currentView === 'table') {{
          cardsView.style.display = 'none';
          tableView.style.display = 'block';
          mapContainer.style.display = 'none';
          manageView.style.display = 'none';
          renderTable();
        }} else if (currentView === 'map') {{
          cardsView.style.display = 'none';
          tableView.style.display = 'none';
          mapContainer.style.display = 'block';
          manageView.style.display = 'none';
          renderMap();
        }} else if (currentView === 'sites') {{
          cardsView.style.display = 'none';
          tableView.style.display = 'none';
          mapContainer.style.display = 'none';
          manageView.style.display = 'flex';
          renderManageList();
        }}
      }}
    }}

    function resetAllFilters() {{
      activeSalesArea = '';
      activeDistrict = '';
      activeOfficer = '';
      activeEngg = '';
      activePills = {{
        is_24x7: false,
        is_pfs: false,
        has_ev: false,
        has_toilet: false,
        has_air: false
      }};

      document.querySelectorAll('.filter-chip').forEach(c => c.classList.remove('active'));
      const chipAll = document.getElementById('chip-area-all');
      if (chipAll) chipAll.classList.add('active');

      document.getElementById('searchInput').value = '';
      document.getElementById('clearSearchBtn').style.display = 'none';

      const fArea = document.getElementById('modalFilterArea');
      if (fArea) fArea.value = '';
      const fDist = document.getElementById('modalFilterDistrict');
      if (fDist) fDist.value = '';
      const fOff = document.getElementById('modalFilterOfficer');
      if (fOff) fOff.value = '';
      const fEngg = document.getElementById('modalFilterEngg');
      if (fEngg) fEngg.value = '';

      applyFilters();
    }}

    function switchView(viewName) {{
      currentView = viewName;

      ['cards', 'table', 'map', 'sites'].forEach(v => {{
        const toggleBtn = document.getElementById('viewToggle' + v.charAt(0).toUpperCase() + v.slice(1));
        if (toggleBtn) {{
          if (v === viewName) toggleBtn.classList.add('active');
          else toggleBtn.classList.remove('active');
        }}
      }});

      ['Cards', 'Table', 'Map', 'Sites'].forEach(v => {{
        const navBtn = document.getElementById('nav' + v);
        if (navBtn) {{
          if (v.toLowerCase() === viewName) navBtn.classList.add('active');
          else navBtn.classList.remove('active');
        }}
      }});

      applyFilters();
      if (viewName === 'map') {{
        setTimeout(renderMap, 150);
      }}
      window.scrollTo({{ top: 0, behavior: 'smooth' }});
    }}

    function renderCards() {{
      const container = document.getElementById('cardsView');
      if (!container) return;

      container.innerHTML = filteredDealers.map(d => {{
        const phone = d.phone;
        const hasPhone = d.has_phone;
        const callHref = hasPhone ? `tel:${{phone}}` : (d.so.phone ? `tel:${{d.so.phone}}` : '#');
        const waHref = hasPhone ? `https://wa.me/91${{phone}}?text=${{encodeURIComponent(`Hello ${{d.name}}, regards from BPCL Belgaum Territory.`)}}` : '#';
        const mapsHref = (d.lat && d.lng) 
          ? `https://www.google.com/maps/dir/?api=1&destination=${{d.lat}},${{d.lng}}`
          : `https://www.google.com/maps/search/?api=1&query=${{encodeURIComponent(d.name + ' ' + d.dist)}}`;

        let badges = `<span class="badge">${{d.area.replace(' Retail', '')}}</span>`;
        if (d._distKm != null && d._distKm < 9999) {{
          badges += `<span class="badge nearest-dist-badge">📍 ${{formatDistance(d._distKm)}}</span>`;
        }}
        if (d.amen.is_24x7) badges += `<span class="badge badge-247">24×7</span>`;
        if (d.amen.is_pfs) badges += `<span class="badge badge-pfs">PFS</span>`;
        if (d.is_custom) badges += `<span class="badge badge-custom">Custom</span>`;

        let priceHtml = '';
        if (d.prices && (d.prices.HSD || d.prices.EBMS)) {{
          priceHtml = `
            <div class="card-prices">
              ${{d.prices.HSD ? `<span>HSD: <strong>₹${{d.prices.HSD}}</strong></span>` : ''}}
              ${{d.prices.HSD && d.prices.EBMS ? `<span>•</span>` : ''}}
              ${{d.prices.EBMS ? `<span>EBMS: <strong>₹${{d.prices.EBMS}}</strong></span>` : ''}}
            </div>
          `;
        }}

        return `
          <div class="dealer-card">
            <div>
              <div class="card-top">
                <span class="roid-tag">#${{d.id}}</span>
                <div class="badge-group">${{badges}}</div>
              </div>
              
              <h3 class="card-title" onclick="openDealerModal(${{d.id}})">${{d.name}}</h3>
              
              <div class="card-location">
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>
                <span><strong>${{d.dist}}</strong> • ${{d.addr || 'Belgaum Area'}}</span>
              </div>

              <div class="card-contact-box">
                <div class="contact-row">
                  <span class="contact-label">Dealer Mobile:</span>
                  <span class="contact-value" style="color:${{hasPhone ? '#065f46' : '#94a3b8'}}">${{d.phone_disp}}</span>
                </div>
                ${{d.email ? `
                  <div class="contact-row">
                    <span class="contact-label">Dealer Email:</span>
                    <a href="mailto:${{d.email}}" class="contact-value" style="color:var(--bpcl-blue); text-decoration:none; font-size:11px; max-width:180px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${{d.email}}</a>
                  </div>
                ` : ''}}
                <div class="contact-row">
                  <span class="contact-label">Sales Officer:</span>
                  <span class="contact-value">${{d.so.name}}</span>
                </div>
                <div class="contact-row">
                  <span class="contact-label">Engg Officer:</span>
                  <span class="contact-value" style="color:#c2410c;">${{d.eo.name}}</span>
                </div>
              </div>

              ${{priceHtml}}
            </div>

            <div class="card-actions">
              ${{hasPhone ? `
                <a href="${{callHref}}" class="btn-action btn-call" title="Call Dealer">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
                  <span>Call</span>
                </a>
                <a href="${{waHref}}" target="_blank" class="btn-action btn-wa" title="WhatsApp Dealer">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/></svg>
                  <span>WhatsApp</span>
                </a>
              ` : `
                <a href="${{callHref}}" class="btn-action btn-call" style="grid-column: span 2;" title="Call Sales Officer">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
                  <span>Call Officer</span>
                </a>
              `}}

              <a href="${{mapsHref}}" target="_blank" class="btn-action btn-icon-only" title="Google Maps Directions">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="3 11 22 2 13 21 11 13 3 11"/></svg>
              </a>

              <button onclick="openDealerModal(${{d.id}})" class="btn-action btn-icon-only" title="All Details">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>
              </button>
            </div>
          </div>
        `;
      }}).join('');
    }}

    function renderTable() {{
      const tbody = document.getElementById('tableBody');
      tbody.innerHTML = filteredDealers.map(d => {{
        const phone = d.phone;
        const hasPhone = d.has_phone;
        const callHref = hasPhone ? `tel:${{phone}}` : (d.so.phone ? `tel:${{d.so.phone}}` : '#');
        const mapsHref = (d.lat && d.lng) 
          ? `https://www.google.com/maps/dir/?api=1&destination=${{d.lat}},${{d.lng}}`
          : `https://www.google.com/maps/search/?api=1&query=${{encodeURIComponent(d.name)}}`;

        return `
          <tr>
            <td style="font-weight:700; color:var(--bpcl-blue);">#${{d.id}}</td>
            <td>
              <div style="font-weight:700; color:var(--slate-900); cursor:pointer;" onclick="openDealerModal(${{d.id}})">${{d.name}}</div>
              <div style="font-size:11px; color:var(--slate-400);">${{d.addr || d.dist}}</div>
            </td>
            <td>
              ${{hasPhone ? `<a href="${{callHref}}" style="color:#065f46; font-weight:700; text-decoration:none;">${{d.phone_disp}}</a>` : '<span style="color:#94a3b8">N/A</span>'}}
            </td>
            <td>
              ${{d.email ? `<a href="mailto:${{d.email}}" style="color:var(--bpcl-blue); text-decoration:none; font-size:11px;">${{d.email}}</a>` : '<span style="color:#94a3b8">—</span>'}}
            </td>
            <td>${{d.area}}</td>
            <td>${{d.dist}}</td>
            <td>
              <div>${{d.so.name}}</div>
              <a href="tel:${{d.so.phone}}" style="font-size:11px; color:var(--bpcl-blue); text-decoration:none;">${{d.so.phone_disp}}</a>
            </td>
            <td>
              <div>${{d.eo.name}}</div>
              <a href="tel:${{d.eo.phone}}" style="font-size:11px; color:#c2410c; text-decoration:none;">${{d.eo.phone_disp}}</a>
            </td>
            <td style="text-align:right; white-space:nowrap;">
              ${{hasPhone ? `<a href="https://wa.me/91${{phone}}" target="_blank" style="display:inline-block; padding:4px; color:#16a34a;" title="WhatsApp"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/></svg></a>` : ''}}
              <a href="${{mapsHref}}" target="_blank" style="display:inline-block; padding:4px; color:var(--bpcl-blue);" title="Navigate"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="3 11 22 2 13 21 11 13 3 11"/></svg></a>
              <button onclick="openSiteEditModal(${{d.id}})" style="background:none; border:none; padding:4px; color:var(--bpcl-blue); cursor:pointer;" title="Edit Site"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg></button>
              <button onclick="openDealerModal(${{d.id}})" style="background:none; border:none; padding:4px; color:var(--slate-600); cursor:pointer;"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg></button>
            </td>
          </tr>
        `;
      }}).join('');
    }}

    function renderManageList() {{
      const container = document.getElementById('manageCardsList');
      if (!container) return;

      container.innerHTML = filteredDealers.map(d => {{
        return `
          <div class="manage-card">
            <div class="manage-card-header">
              <div style="display:flex; align-items:center; gap:6px;">
                <span class="roid-tag">#${{d.id}}</span>
                <span style="font-size:11px; font-weight:700; color:var(--slate-600);">${{d.area}}</span>
                ${{d.is_custom ? `<span class="badge badge-custom">Custom Added</span>` : (d.is_modified ? `<span class="badge" style="background:#fef3c7; color:#92400e;">Modified</span>` : '')}}
              </div>
              <div class="manage-btns">
                <button onclick="openSiteEditModal(${{d.id}})" style="background:var(--slate-100); border:1px solid var(--slate-300); color:var(--bpcl-blue); font-weight:700; font-size:11px; padding:4px 8px; border-radius:6px; cursor:pointer; display:flex; align-items:center; gap:3px;">
                  ✏️ Edit
                </button>
                <button onclick="openDealerModal(${{d.id}})" style="background:var(--slate-100); border:1px solid var(--slate-300); color:var(--slate-700); font-weight:700; font-size:11px; padding:4px 8px; border-radius:6px; cursor:pointer;">
                  👁️ View
                </button>
                <button onclick="confirmDeleteSite(${{d.id}})" style="background:#fee2e2; border:1px solid #fecaca; color:#dc2626; font-weight:700; font-size:11px; padding:4px 8px; border-radius:6px; cursor:pointer;" title="Delete site">
                  🗑️
                </button>
              </div>
            </div>

            <div style="font-size:14px; font-weight:800; color:var(--slate-900);">${{d.name}}</div>
            <div style="font-size:11px; color:var(--slate-500);">${{d.dist}} • ${{d.addr || 'Belgaum Area'}}</div>
            
            <div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:6px; font-size:11px; background:var(--slate-50); padding:6px 8px; border-radius:6px;">
              <div><strong>Dealer:</strong> ${{d.phone_disp || 'N/A'}} ${{d.email ? `(${{d.email}})` : ''}}</div>
              <div><strong>SO:</strong> ${{d.so.name}} • <strong>EO:</strong> ${{d.eo.name}}</div>
            </div>
          </div>
        `;
      }}).join('');
    }}

    // =========================================================================
    // MAP, CUSTOM FUEL PUMP PIN & GPS LOCATION LOGIC
    // =========================================================================
    function getPinIcon(area) {{
      const iconUrl = colorByArea ? (PIN_ICONS[area] || PIN_BLUE) : PIN_BLUE;
      return L.icon({{
        iconUrl: iconUrl,
        iconSize: [26, 36],
        iconAnchor: [13, 36],
        popupAnchor: [0, -32],
        className: 'ro-pin-icon'
      }});
    }}

    function renderMap() {{
      const container = document.getElementById('mapView');
      if (!container || typeof L === 'undefined') return;

      if (!mapInstance) {{
        mapInstance = L.map('mapView', {{
          zoomControl: true,
          attributionControl: true
        }}).setView([15.65, 75.1], 8);

        L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
          maxZoom: 18,
          attribution: '&copy; OpenStreetMap | BPCL'
        }}).addTo(mapInstance);
        mapMarkersLayer = L.layerGroup().addTo(mapInstance);
      }}

      mapMarkersLayer.clearLayers();
      markerRegistry = {{}};
      const bounds = [];
      let count = 0;

      filteredDealers.forEach(d => {{
        if (d.lat && d.lng) {{
          count++;
          bounds.push([d.lat, d.lng]);
          const pin = getPinIcon(d.area);

          const marker = L.marker([d.lat, d.lng], {{ icon: pin }});

          const popupContent = `
            <div style="font-family:inherit; font-size:12px; min-width:185px;">
              <div style="font-size:10px; color:#0044a8; font-weight:700;">#${{d.id}} • ${{d.area}}</div>
              <strong style="font-size:13px; color:#0f172a; display:block; margin:2px 0 3px;">${{d.name}}</strong>
              <div style="color:#64748b; margin-bottom:4px; font-size:11px;">${{d.dist}}</div>
              ${{d._distKm != null && d._distKm < 9999 ? `<div style="color:#0369a1; font-weight:800; font-size:11.5px; margin-bottom:4px;">📍 ${{formatDistance(d._distKm)}} from your location</div>` : ''}}
              <div style="font-size:11px; margin-bottom:2px;"><strong>SO:</strong> ${{d.so.name}} (${{d.so.phone_disp}})</div>
              <div style="font-size:11px; margin-bottom:6px;"><strong>EO:</strong> ${{d.eo.name}} (${{d.eo.phone_disp}})</div>
              <div style="display:flex; gap:6px; margin-top:4px;">
                <a href="https://www.google.com/maps/dir/?api=1&destination=${{d.lat}},${{d.lng}}" target="_blank" style="flex:1; text-align:center; background:#0044a8; color:white; padding:5px 8px; border-radius:6px; text-decoration:none; font-weight:700; font-size:11px;">Navigate</a>
                ${{d.has_phone ? `<a href="tel:${{d.phone}}" style="background:#059669; color:white; padding:5px 8px; border-radius:6px; text-decoration:none; font-weight:700; font-size:11px;">Call</a>` : ''}}
              </div>
            </div>
          `;

          marker.bindPopup(popupContent);
          markerRegistry[d.id] = marker;
          mapMarkersLayer.addLayer(marker);
        }}
      }});

      // Re-add user GPS marker & connector line if active
      if (userLocation && userGpsMarker) {{
        userGpsMarker.addTo(mapInstance);
        if (userGpsCircle) userGpsCircle.addTo(mapInstance);
        if (nearestConnectorLine) nearestConnectorLine.addTo(mapInstance);
      }}

      if (!userLocation && bounds.length > 0) {{
        mapInstance.fitBounds(bounds, {{ padding: [30, 30] }});
      }}

      setTimeout(() => {{
        if (mapInstance) mapInstance.invalidateSize();
      }}, 200);
    }}

    function togglePinColors() {{
      colorByArea = !colorByArea;
      const txt = document.getElementById('colorToggleText');
      if (txt) txt.textContent = colorByArea ? 'Area Colors' : 'BPCL Blue';
      renderMap();
      showToast(colorByArea ? 'Pins: Color-coded by Sales Area' : 'Pins: Unified BPCL Blue');
    }}

    function resetMapBounds() {{
      const bounds = [];
      filteredDealers.forEach(d => {{
        if (d.lat && d.lng) bounds.push([d.lat, d.lng]);
      }});
      if (bounds.length > 0 && mapInstance) {{
        mapInstance.fitBounds(bounds, {{ padding: [30, 30] }});
      }}
    }}

    // Haversine geodesic distance in km
    function calcDistanceKm(lat1, lon1, lat2, lon2) {{
      const R = 6371;
      const dLat = (lat2 - lat1) * (Math.PI / 180);
      const dLon = (lon2 - lon1) * (Math.PI / 180);
      const a = Math.sin(dLat / 2) * Math.sin(dLat / 2) +
                Math.cos(lat1 * (Math.PI / 180)) * Math.cos(lat2 * (Math.PI / 180)) *
                Math.sin(dLon / 2) * Math.sin(dLon / 2);
      const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
      return R * c;
    }}

    function formatDistance(distKm) {{
      if (distKm < 1) return Math.round(distKm * 1000) + ' m';
      return distKm.toFixed(1) + ' km';
    }}

    function toggleGPS(focusMap = false) {{
      const btn = document.getElementById('btnGps');
      const txt = document.getElementById('gpsBtnText');
      if (txt) txt.textContent = 'Locating...';

      if (!navigator.geolocation) {{
        showToast('Geolocation is not supported on this browser.');
        if (txt) txt.textContent = '📍 Nearest Sites';
        return;
      }}

      navigator.geolocation.getCurrentPosition(
        pos => {{
          handleLocationSuccess(pos.coords.latitude, pos.coords.longitude, pos.coords.accuracy, focusMap);
        }},
        err => {{
          console.warn('Geolocation error:', err);
          let msg = 'Could not get GPS location. Please check browser permissions.';
          if (err.code === 1) msg = 'Location access denied. Please allow GPS access in site settings.';
          showToast(msg);
          if (txt) txt.textContent = '📍 Nearest Sites';
        }},
        {{ enableHighAccuracy: true, timeout: 10000, maximumAge: 30000 }}
      );
    }}

    function handleLocationSuccess(lat, lng, accuracy, focusMap = false) {{
      userLocation = {{ lat, lng, accuracy }};
      const btn = document.getElementById('btnGps');
      const txt = document.getElementById('gpsBtnText');
      if (btn) btn.classList.add('active');
      if (txt) txt.textContent = '📍 GPS Active';

      // Calculate distance for all dealers
      DEALERS_DATA.forEach(d => {{
        if (d.lat && d.lng) {{
          d._distKm = calcDistanceKm(lat, lng, d.lat, d.lng);
        }} else {{
          d._distKm = 999999;
        }}
      }});

      // Sort dealers by distance ascending
      const sortedByDist = [...DEALERS_DATA].filter(d => d.lat && d.lng).sort((a, b) => a._distKm - b._distKm);
      const topNearest = sortedByDist.slice(0, 6);

      // Create/update user GPS pulsating marker (only if Leaflet loaded)
      if (typeof L !== 'undefined') {{
        if (!mapInstance) renderMap();
        if (userGpsMarker && mapInstance) mapInstance.removeLayer(userGpsMarker);
        if (userGpsCircle && mapInstance) mapInstance.removeLayer(userGpsCircle);
        if (nearestConnectorLine && mapInstance) mapInstance.removeLayer(nearestConnectorLine);

        const userIcon = L.divIcon({{
          className: 'gps-marker-container',
          html: '<div class="gps-marker"><div class="gps-pulse"></div><div class="gps-dot"></div></div>',
          iconSize: [22, 22],
          iconAnchor: [11, 11]
        }});

        userGpsMarker = L.marker([lat, lng], {{ icon: userIcon, zIndexOffset: 2000 }});
        userGpsMarker.bindPopup(`
          <div style="font-size:12px; font-weight:600;">
            <strong>📍 Your Current GPS Location</strong>
            <div style="color:#64748b; font-size:11px; margin-top:2px;">Accuracy: &plusmn;${{Math.round(accuracy || 20)}}m</div>
          </div>
        `);

        userGpsCircle = L.circle([lat, lng], {{
          radius: Math.max(accuracy || 40, 60),
          color: '#0066ff',
          fillColor: '#0066ff',
          fillOpacity: 0.12,
          weight: 1.5
        }});

        if (mapInstance) {{
          userGpsMarker.addTo(mapInstance);
          userGpsCircle.addTo(mapInstance);
        }}
      }}

      // Populate Nearest Drawer
      const drawer = document.getElementById('nearestDrawer');
      const list = document.getElementById('nearestCardsList');
      if (drawer && list) {{
        drawer.style.display = 'flex';
        drawer.classList.remove('minimized');
        document.getElementById('nearestCountBadge').textContent = `${{topNearest.length}} sites`;

        list.innerHTML = topNearest.map((s, idx) => `
          <div class="nearest-station-card ${{idx === 0 ? 'active' : ''}}" onclick="focusStation('${{s.id}}', ${{s.lat}}, ${{s.lng}})">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:4px;">
              <span class="nearest-dist-badge">📍 ${{formatDistance(s._distKm)}}</span>
              <span style="font-size:10px; color:#64748b; font-weight:700;">#${{s.id}}</span>
            </div>
            <strong style="font-size:12px; color:#0f172a; line-height:1.2; margin-bottom:3px; display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden;">
              ${{s.name}}
            </strong>
            <div style="font-size:10.5px; color:#64748b; margin-bottom:6px;">${{s.area.replace(' Retail', '')}} • ${{s.dist}}</div>
            <div style="display:flex; gap:6px; margin-top:auto;">
              <a href="https://www.google.com/maps/dir/?api=1&destination=${{s.lat}},${{s.lng}}" target="_blank" onclick="event.stopPropagation()" style="flex:1; text-align:center; background:#0044a8; color:white; padding:5px 6px; border-radius:6px; font-size:10.5px; font-weight:700; text-decoration:none;">Directions</a>
              ${{s.has_phone ? `<a href="tel:${{s.phone}}" onclick="event.stopPropagation()" style="background:#059669; color:white; padding:5px 6px; border-radius:6px; font-size:10.5px; font-weight:700; text-decoration:none;">Call</a>` : ''}}
            </div>
          </div>
        `).join('');
      }}

      // Draw dashed connector line to closest outlet
      if (topNearest.length > 0 && typeof L !== 'undefined' && mapInstance) {{
        const closest = topNearest[0];
        nearestConnectorLine = L.polyline([[lat, lng], [closest.lat, closest.lng]], {{
          color: '#0044a8',
          weight: 2.5,
          dashArray: '5, 8',
          opacity: 0.75
        }}).addTo(mapInstance);

        if (focusMap || currentView === 'map') {{
          const fitBoundsPts = [[lat, lng]];
          topNearest.slice(0, 3).forEach(s => fitBoundsPts.push([s.lat, s.lng]));
          mapInstance.fitBounds(fitBoundsPts, {{ padding: [60, 60], maxZoom: 14 }});
        }}
      }}

      // If user enabled "Nearest" filter chip or is on cards view, update cards view
      if (sortByDistanceActive || currentView === 'cards') {{
        renderCards();
      }}

      showToast(`Nearest: ${{topNearest[0] ? topNearest[0].name + ' (' + formatDistance(topNearest[0]._distKm) + ')' : ''}}`);
    }}

    function toggleGPSFilter() {{
      sortByDistanceActive = !sortByDistanceActive;
      const chip = document.getElementById('chip-nearest');
      if (chip) {{
        if (sortByDistanceActive) chip.classList.add('active');
        else chip.classList.remove('active');
      }}

      if (sortByDistanceActive) {{
        if (!userLocation) {{
          toggleGPS(false);
        }} else {{
          showToast('Sorted by nearest to your GPS location');
          applyFilters();
        }}
      }} else {{
        applyFilters();
      }}
    }}

    function focusStation(id, lat, lng) {{
      if (!mapInstance) return;
      mapInstance.flyTo([lat, lng], 15, {{ duration: 0.8 }});
      const marker = markerRegistry[id];
      if (marker) {{
        setTimeout(() => marker.openPopup(), 450);
      }}
    }}

    function toggleDrawer() {{
      const drawer = document.getElementById('nearestDrawer');
      const icon = document.getElementById('drawerToggleIcon');
      if (drawer) {{
        drawer.classList.toggle('minimized');
        if (icon) {{
          icon.textContent = drawer.classList.contains('minimized') ? '▲ Expand' : '▼ Minimize';
        }}
      }}
    }}

    // =========================================================================
    // UNIVERSAL SITE QR CODE & AUTO GPS SITE MATCHER
    // =========================================================================
    const SITE_QR_URL = "{SITE_QR_URL}";
    function getQrCardDataUrl() {{
      const img = document.getElementById('qrCardPreviewImg');
      return img ? img.src : '';
    }}

    function openQrModal() {{
      const modal = document.getElementById('qrModal');
      if (modal) modal.style.display = 'flex';
    }}

    function closeQrModal() {{
      const modal = document.getElementById('qrModal');
      if (modal) modal.style.display = 'none';
    }}

    function copyQrLink() {{
      if (navigator.clipboard && navigator.clipboard.writeText) {{
        navigator.clipboard.writeText(SITE_QR_URL).then(() => {{
          showToast('QR link copied to clipboard!');
        }}).catch(() => fallbackCopyText(SITE_QR_URL, 'QR link copied!'));
      }} else {{
        fallbackCopyText(SITE_QR_URL, 'QR link copied!');
      }}
    }}

    function fallbackCopyText(text, successMsg) {{
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      try {{
        document.execCommand('copy');
        showToast(successMsg || 'Copied!');
      }} catch (e) {{
        showToast('Could not copy link');
      }}
      document.body.removeChild(ta);
    }}

    function downloadQrImage() {{
      const a = document.createElement('a');
      a.href = 'bpcl_site_locator_qr.png';
      a.download = 'BPCL_Belgaum_Site_Locator_QR.png';
      // Fallback to embedded base64 if file URL isn't available offline
      if (location.protocol === 'file:') {{
        a.href = getQrCardDataUrl();
      }}
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      showToast('Downloading BPCL Site QR Code...');
    }}

    function printQrCard() {{
      const w = window.open('', '_blank', 'width=680,height=880');
      if (!w) {{
        showToast('Please allow popups to print QR card.');
        return;
      }}
      w.document.write(`<!DOCTYPE html><html><head><title>BPCL Site Locator QR</title><style>body{{margin:0;display:flex;align-items:center;justify-content:center;min-height:100vh;background:#fff;}}img{{max-width:95vw;max-height:95vh;}}</style></head><body><img src="${{getQrCardDataUrl()}}" onload="window.print();"/></body></html>`);
      w.document.close();
    }}

    function dismissQrScanOverlay() {{
      const overlay = document.getElementById('qrScanOverlay');
      if (overlay) overlay.style.display = 'none';
    }}

    function startSiteQrAutoMatch() {{
      const overlay = document.getElementById('qrScanOverlay');
      const title = document.getElementById('qrScanTitle');
      const desc = document.getElementById('qrScanDesc');
      const actions = document.getElementById('qrScanActions');
      const cancelBtn = document.getElementById('qrScanCancelBtn');

      if (overlay) overlay.style.display = 'flex';
      if (title) title.textContent = 'Locating Your BPCL Site...';
      if (desc) desc.textContent = 'Please allow GPS location access so we can match your coordinates to the exact retail outlet.';
      if (actions) actions.style.display = 'none';
      if (cancelBtn) cancelBtn.style.display = 'inline-block';

      if (!navigator.geolocation) {{
        if (title) title.textContent = 'GPS Not Supported';
        if (desc) desc.textContent = 'Your browser does not support GPS geolocation. Please search for the site manually.';
        if (actions) actions.style.display = 'flex';
        if (cancelBtn) cancelBtn.style.display = 'none';
        return;
      }}

      navigator.geolocation.getCurrentPosition(
        pos => {{
          const lat = pos.coords.latitude;
          const lng = pos.coords.longitude;
          const accuracy = pos.coords.accuracy;

          handleLocationSuccess(lat, lng, accuracy, false);

          const sorted = [...DEALERS_DATA]
            .filter(d => d.lat && d.lng)
            .sort((a, b) => a._distKm - b._distKm);

          dismissQrScanOverlay();

          if (sorted.length > 0) {{
            openDealerModal(sorted[0].id, {{
              fromQrScan: true,
              userLat: lat,
              userLng: lng,
              accuracy: accuracy,
              nearby: sorted.slice(0, 3)
            }});
          }} else {{
            showToast('No sites with GPS coordinates found.');
          }}
        }},
        err => {{
          if (title) title.textContent = 'Could Not Match Location';
          let msg = 'Unable to get your current GPS coordinates. Please check location settings and retry.';
          if (err && err.code === 1) {{
            msg = 'Location permission was denied. Please allow GPS access in your browser site settings, then tap Retry.';
          }}
          if (desc) desc.textContent = msg;
          if (actions) actions.style.display = 'flex';
          if (cancelBtn) cancelBtn.style.display = 'none';
        }},
        {{ enableHighAccuracy: true, timeout: 12000, maximumAge: 0 }}
      );
    }}

    // =========================================================================
    // SITE ADD & EDIT HANDLING (CRUD)
    // =========================================================================
    function openSiteEditModal(roid) {{
      const modal = document.getElementById('siteEditModal');
      const form = document.getElementById('siteForm');
      form.reset();

      if (roid) {{
        // EDIT MODE
        const d = DEALERS_DATA.find(x => x.id === roid);
        if (!d) return;

        document.getElementById('siteEditTitle').textContent = `Edit Site: #${{d.id}}`;
        document.getElementById('formMode').value = 'edit';
        document.getElementById('formRoid').value = d.id;
        document.getElementById('formRoid').readOnly = true;

        document.getElementById('formName').value = d.name || '';
        document.getElementById('formArea').value = d.area || 'Desur Retail';
        document.getElementById('formDist').value = d.dist || 'Belgaum (Belagavi)';
        document.getElementById('formPhone').value = d.phone || '';
        document.getElementById('formEmail').value = d.email || '';
        document.getElementById('formPin').value = d.pin || '';
        document.getElementById('formAddr').value = d.addr || '';
        document.getElementById('formLat').value = d.lat || '';
        document.getElementById('formLng').value = d.lng || '';

        document.getElementById('formSoName').value = d.so.name || '';
        document.getElementById('formSoPhone').value = d.so.phone || '';
        document.getElementById('formEoName').value = d.eo.name || '';
        document.getElementById('formEoPhone').value = d.eo.phone || '';

        document.getElementById('formPriceHsd').value = (d.prices && d.prices.HSD) ? d.prices.HSD : '98.72';
        document.getElementById('formPriceEbms').value = (d.prices && d.prices.EBMS) ? d.prices.EBMS : '110.77';

        // Amenities
        const amen = d.amen || {{}};
        document.getElementById('formAmen247').checked = !!amen.is_24x7;
        document.getElementById('formAmenPfs').checked = !!amen.is_pfs;
        document.getElementById('formAmenEv').checked = !!amen.has_ev;
        document.getElementById('formAmenToilet').checked = !!amen.has_toilet;
        document.getElementById('formAmenAir').checked = !!amen.has_air;
        document.getElementById('formAmenNitrogen').checked = !!amen.has_nitrogen;
        document.getElementById('formAmenMak').checked = !!amen.has_mak;
        document.getElementById('formAmenWater').checked = !!amen.has_water;
        document.getElementById('formAmenUpi').checked = !!amen.has_upi;
        document.getElementById('formAmenCard').checked = !!amen.has_card;
        document.getElementById('formAmenFleet').checked = !!amen.has_fleet;
      }} else {{
        // ADD MODE
        document.getElementById('siteEditTitle').textContent = 'Add New Retail Outlet';
        document.getElementById('formMode').value = 'add';
        
        // Suggest next highest numeric ID
        const maxId = DEALERS_DATA.reduce((max, cur) => cur.id > max ? cur.id : max, 900000);
        document.getElementById('formRoid').value = maxId + 1;
        document.getElementById('formRoid').readOnly = false;

        document.getElementById('formArea').value = 'Desur Retail';
        handleFormAreaChange('Desur Retail');
        document.getElementById('formDist').value = 'Belgaum (Belagavi)';
        document.getElementById('formPriceHsd').value = '98.72';
        document.getElementById('formPriceEbms').value = '110.77';
      }}

      modal.style.display = 'flex';
      document.body.style.overflow = 'hidden';
    }}

    function closeSiteEditModal() {{
      document.getElementById('siteEditModal').style.display = 'none';
      document.body.style.overflow = 'auto';
    }}

    function handleFormAreaChange(area) {{
      const defs = OFFICER_DEFAULTS[area];
      if (defs) {{
        document.getElementById('formSoName').value = defs.so.name;
        document.getElementById('formSoPhone').value = defs.so.phone;
        document.getElementById('formEoName').value = defs.eo.name;
        document.getElementById('formEoPhone').value = defs.eo.phone;
      }}
    }}

    function getCurrentGPS() {{
      if ('geolocation' in navigator) {{
        showToast('Acquiring current GPS coordinates...');
        navigator.geolocation.getCurrentPosition(
          (pos) => {{
            document.getElementById('formLat').value = pos.coords.latitude.toFixed(6);
            document.getElementById('formLng').value = pos.coords.longitude.toFixed(6);
            showToast('GPS coordinates updated!');
          }},
          (err) => {{
            alert('Unable to retrieve GPS: ' + err.message);
          }},
          {{ enableHighAccuracy: true, timeout: 8000 }}
        );
      }} else {{
        alert('Geolocation is not supported by your browser.');
      }}
    }}

    function handleSaveSite(e) {{
      e.preventDefault();
      const mode = document.getElementById('formMode').value;
      const roid = parseInt(document.getElementById('formRoid').value, 10);
      const name = document.getElementById('formName').value.trim().toUpperCase();
      const area = document.getElementById('formArea').value;
      const dist = document.getElementById('formDist').value;
      const phone = document.getElementById('formPhone').value.trim().replace(/[^0-9]/g, '');
      const email = document.getElementById('formEmail').value.trim();
      const addr = document.getElementById('formAddr').value.trim();
      const pin = document.getElementById('formPin').value.trim();
      const lat = parseFloat(document.getElementById('formLat').value) || null;
      const lng = parseFloat(document.getElementById('formLng').value) || null;

      const soName = document.getElementById('formSoName').value.trim();
      const soPhone = document.getElementById('formSoPhone').value.trim().replace(/[^0-9]/g, '');
      const eoName = document.getElementById('formEoName').value.trim();
      const eoPhone = document.getElementById('formEoPhone').value.trim().replace(/[^0-9]/g, '');

      const hsd = parseFloat(document.getElementById('formPriceHsd').value) || null;
      const ebms = parseFloat(document.getElementById('formPriceEbms').value) || null;

      const amen = {{
        is_24x7: document.getElementById('formAmen247').checked,
        is_pfs: document.getElementById('formAmenPfs').checked,
        has_ev: document.getElementById('formAmenEv').checked,
        has_toilet: document.getElementById('formAmenToilet').checked,
        has_air: document.getElementById('formAmenAir').checked,
        has_nitrogen: document.getElementById('formAmenNitrogen').checked,
        has_mak: document.getElementById('formAmenMak').checked,
        has_water: document.getElementById('formAmenWater').checked,
        has_parking: false,
        has_upi: document.getElementById('formAmenUpi').checked,
        has_card: document.getElementById('formAmenCard').checked,
        has_fleet: document.getElementById('formAmenFleet').checked
      }};

      const siteObj = {{
        id: roid,
        name: name,
        phone: phone,
        phone_disp: phone ? `+91 ${{phone.slice(-10)}}` : 'N/A',
        has_phone: phone.length >= 10,
        email: email,
        area: area,
        dist: dist,
        addr: addr,
        pin: pin,
        lat: lat,
        lng: lng,
        so: {{
          name: soName || 'Sales Officer',
          phone: soPhone,
          phone_disp: soPhone ? `+91 ${{soPhone.slice(-10)}}` : 'N/A',
          email: OFFICER_DEFAULTS[area] ? OFFICER_DEFAULTS[area].so.email : 'officer@bharatpetroleum.in'
        }},
        eo: {{
          name: eoName || 'Engineering Officer',
          phone: eoPhone,
          phone_disp: eoPhone ? `+91 ${{eoPhone.slice(-10)}}` : 'N/A',
          email: OFFICER_DEFAULTS[area] ? OFFICER_DEFAULTS[area].eo.email : 'engg@bharatpetroleum.in'
        }},
        tc: {{ name: 'Rohit Gangwar', phone: '9909022880', phone_disp: '+91 99090 22880', email: 'rohitgangwar@bharatpetroleum.in' }},
        tm: {{ name: 'Neeraj Jain', phone: '9414047253', phone_disp: '+91 94140 47253', email: 'neerajjain@bharatpetroleum.in' }},
        prods: ['HSD', 'EBMS'],
        prices: {{ HSD: hsd, EBMS: ebms }},
        amen: amen,
        url: '',
        is_custom: mode === 'add',
        is_modified: mode === 'edit'
      }};

      if (mode === 'add') {{
        const exists = DEALERS_DATA.find(x => x.id === roid);
        if (exists) {{
          alert(`An outlet with ROID #${{roid}} already exists! Please use a unique ROID.`);
          return;
        }}
        DEALERS_DATA.unshift(siteObj);
        showToast(`Site #${{roid}} added successfully!`);
      }} else {{
        const idx = DEALERS_DATA.findIndex(x => x.id === roid);
        if (idx !== -1) {{
          DEALERS_DATA[idx] = Object.assign({{}}, DEALERS_DATA[idx], siteObj);
          showToast(`Site #${{roid}} updated!`);
        }}
      }}

      saveState();
      closeSiteEditModal();
    }}

    function editCurrentDealerFromModal() {{
      if (!currentModalDealer) return;
      const roid = currentModalDealer.id;
      closeDealerModal();
      openSiteEditModal(roid);
    }}

    function confirmDeleteSite(roid) {{
      const d = DEALERS_DATA.find(x => x.id === roid);
      if (!d) return;
      if (confirm(`Are you sure you want to remove #${{d.id}} - ${{d.name}}?`)) {{
        DEALERS_DATA = DEALERS_DATA.filter(x => x.id !== roid);
        saveState();
        showToast(`Site #${{roid}} removed`);
      }}
    }}

    function confirmResetDefaults() {{
      if (confirm('Are you sure you want to reset all site modifications and restore the original 410 outlets from Excel?')) {{
        localStorage.removeItem(STORAGE_KEY);
        DEALERS_DATA = [...BASE_DEALERS_DATA];
        saveState();
        showToast('Restored original 410 outlets');
      }}
    }}

    function exportJSONBackup() {{
      const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(DEALERS_DATA, null, 2));
      const link = document.createElement('a');
      link.setAttribute('href', dataStr);
      link.setAttribute('download', `bpcl_dealers_backup_${{DEALERS_DATA.length}}.json`);
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      showToast('Downloaded JSON backup!');
    }}

    // =========================================================================
    // MODAL LOGIC & DETAIL VIEW
    // =========================================================================
    function openDealerModal(roid, matchInfo) {{
      const d = DEALERS_DATA.find(item => item.id === roid);
      if (!d) return;
      currentModalDealer = d;

      // Show GPS match banner when opened from QR scan or when matchInfo is provided
      const banner = document.getElementById('modalGpsMatchBanner');
      if (banner) {{
        if (matchInfo && matchInfo.fromQrScan) {{
          const distKm = d._distKm != null ? d._distKm : 9999;
          const statusEl = document.getElementById('modalMatchStatus');
          const accEl = document.getElementById('modalMatchAccuracy');
          const coordsEl = document.getElementById('modalMatchCoords');
          const nearbyWrap = document.getElementById('modalNearbySwitchers');
          const nearbyBtns = document.getElementById('modalNearbyButtons');

          banner.style.display = 'block';
          if (distKm <= 0.25) {{
            banner.style.background = 'linear-gradient(135deg,#ecfdf5 0%,#d1fae5 100%)';
            banner.style.borderColor = '#10b981';
            statusEl.style.background = '#059669';
            statusEl.style.color = '#ffffff';
            statusEl.textContent = `✓ Exact Site Match • ${{formatDistance(distKm)}}`;
          }} else if (distKm <= 1.0) {{
            banner.style.background = 'linear-gradient(135deg,#eff6ff 0%,#dbeafe 100%)';
            banner.style.borderColor = '#3b82f6';
            statusEl.style.background = '#0044a8';
            statusEl.style.color = '#ffffff';
            statusEl.textContent = `📍 Closest Site • ${{formatDistance(distKm)}} away`;
          }} else {{
            banner.style.background = 'linear-gradient(135deg,#fffbeb 0%,#fef3c7 100%)';
            banner.style.borderColor = '#f59e0b';
            statusEl.style.background = '#d97706';
            statusEl.style.color = '#ffffff';
            statusEl.textContent = `📍 Nearest Outlet • ${{formatDistance(distKm)}} away`;
          }}

          accEl.textContent = matchInfo.accuracy ? `GPS ±${{Math.round(matchInfo.accuracy)}}m` : '';
          coordsEl.textContent = `Your GPS: ${{matchInfo.userLat.toFixed(5)}}, ${{matchInfo.userLng.toFixed(5)}}`;

          const others = (matchInfo.nearby || []).filter(x => x.id !== d.id);
          if (others.length > 0 && nearbyWrap && nearbyBtns) {{
            nearbyWrap.style.display = 'block';
            nearbyBtns.innerHTML = (matchInfo.nearby || []).map(s => `
              <button onclick='openDealerModal(${{JSON.stringify(s.id)}}, window.__lastQrMatchInfo)' style="border:1px solid ${{s.id === d.id ? '#0044a8' : '#cbd5e1'}}; background:${{s.id === d.id ? '#0044a8' : '#ffffff'}}; color:${{s.id === d.id ? '#ffffff' : '#1e293b'}}; border-radius:8px; padding:4px 8px; font-size:10.5px; font-weight:700; cursor:pointer;">
                ${{s.name.length > 18 ? s.name.slice(0, 18) + '…' : s.name}} (${{formatDistance(s._distKm)}})
              </button>
            `).join('');
            window.__lastQrMatchInfo = matchInfo;
          }} else if (nearbyWrap) {{
            nearbyWrap.style.display = 'none';
          }}
        }} else {{
          banner.style.display = 'none';
        }}
      }}

      document.getElementById('modalRoidTag').textContent = `#${{d.id}}`;
      document.getElementById('modalAreaTag').textContent = d.area;
      document.getElementById('modalName').textContent = d.name;
      if (d._distKm != null && d._distKm < 9999) {{
        document.getElementById('modalDistrict').innerHTML = `${{d.dist}}, Karnataka &bull; <span style="color:#fde68a; font-weight:700;">📍 ${{formatDistance(d._distKm)}} away</span>`;
      }} else {{
        document.getElementById('modalDistrict').textContent = `${{d.dist}}, Karnataka`;
      }}

      const callBtn = document.getElementById('modalCallBtn');
      const waBtn = document.getElementById('modalWaBtn');
      const navBtn = document.getElementById('modalNavBtn');

      if (d.has_phone) {{
        callBtn.href = `tel:${{d.phone}}`;
        callBtn.style.opacity = '1';
        callBtn.style.pointerEvents = 'auto';

        waBtn.href = `https://wa.me/91${{d.phone}}?text=${{encodeURIComponent(`Hello ${{d.name}}, regards from BPCL Belgaum Territory.`)}}`;
        waBtn.style.opacity = '1';
        waBtn.style.pointerEvents = 'auto';
      }} else {{
        callBtn.href = d.so.phone ? `tel:${{d.so.phone}}` : '#';
        callBtn.style.opacity = '1';
        waBtn.href = '#';
        waBtn.style.opacity = '0.4';
        waBtn.style.pointerEvents = 'none';
      }}

      if (d.lat && d.lng) {{
        navBtn.href = `https://www.google.com/maps/dir/?api=1&destination=${{d.lat}},${{d.lng}}`;
      }} else {{
        navBtn.href = `https://www.google.com/maps/search/?api=1&query=${{encodeURIComponent(d.name + ' ' + d.dist)}}`;
      }}

      document.getElementById('modalAddress').textContent = d.addr || `${{d.dist}}, Karnataka`;
      document.getElementById('modalPin').textContent = d.pin || 'N/A';
      document.getElementById('modalCoords').textContent = (d.lat && d.lng) ? `${{d.lat.toFixed(4)}}, ${{d.lng.toFixed(4)}}` : 'N/A';

      // Dealer Email
      const emailRow = document.getElementById('modalDealerEmailRow');
      const emailLink = document.getElementById('modalDealerEmailLink');
      if (d.email) {{
        emailRow.style.display = 'flex';
        emailLink.textContent = d.email;
        emailLink.href = `mailto:${{d.email}}`;
      }} else {{
        emailRow.style.display = 'none';
      }}

      // Sales Officer
      document.getElementById('modalSoName').textContent = d.so.name;
      document.getElementById('modalSoPhone').textContent = d.so.phone_disp;
      document.getElementById('modalSoPhoneLink').href = d.so.phone ? `tel:${{d.so.phone}}` : '#';
      document.getElementById('modalSoEmailLink').href = d.so.email ? `mailto:${{d.so.email}}` : '#';

      // Engineering Officer
      document.getElementById('modalEoName').textContent = d.eo.name;
      document.getElementById('modalEoPhone').textContent = d.eo.phone_disp;
      document.getElementById('modalEoPhoneLink').href = d.eo.phone ? `tel:${{d.eo.phone}}` : '#';
      document.getElementById('modalEoEmailLink').href = d.eo.email ? `mailto:${{d.eo.email}}` : '#';

      // Reset Copy Button
      const copyBtn = document.getElementById('copyCardBtn');
      const label = document.getElementById('copyBtnLabel');
      if (label) label.textContent = 'Copy Card';
      if (copyBtn) {{
        copyBtn.style.background = 'var(--slate-200)';
        copyBtn.style.color = 'var(--slate-800)';
        copyBtn.style.borderColor = 'transparent';
      }}

      // Fuel prices
      const pricesBox = document.getElementById('modalPrices');
      if (d.prices && Object.keys(d.prices).length > 0) {{
        pricesBox.innerHTML = Object.entries(d.prices).map(([prod, price]) => `
          <div style="background:#ffffff; border:1px solid var(--slate-200); padding:6px 10px; border-radius:8px; display:flex; align-items:center; gap:6px;">
            <strong style="color:var(--slate-800);">${{prod}}:</strong>
            <span style="color:#059669; font-weight:800; font-size:13px;">₹${{price}}</span>
          </div>
        `).join('');
      }} else {{
        pricesBox.innerHTML = `<span style="color:var(--slate-400); font-style:italic;">No active fuel price records</span>`;
      }}

      // Amenities checklist
      const amenBox = document.getElementById('modalAmenities');
      const amens = [
        {{ label: '24x7 Operation', val: d.amen.is_24x7 }},
        {{ label: 'Pure For Sure (PFS)', val: d.amen.is_pfs }},
        {{ label: 'EV Charging Hub', val: d.amen.has_ev }},
        {{ label: 'Customer Restroom', val: d.amen.has_toilet }},
        {{ label: 'Nitrogen Air', val: d.amen.has_nitrogen }},
        {{ label: 'Digital Air Gauge', val: d.amen.has_air }},
        {{ label: 'MAK Lubes Store', val: d.amen.has_mak }},
        {{ label: 'Free Clean Water', val: d.amen.has_water }},
        {{ label: 'Vehicle Parking', val: d.amen.has_parking }},
        {{ label: 'UPI Accepted', val: d.amen.has_upi }},
        {{ label: 'Card Payment', val: d.amen.has_card }},
        {{ label: 'Smart Fleet', val: d.amen.has_fleet }}
      ];

      amenBox.innerHTML = amens.map(a => `
        <div class="amenity-item ${{a.val ? 'active' : ''}}">
          <span style="color:${{a.val ? '#059669' : '#cbd5e1'}}; font-weight:bold;">${{a.val ? '✓' : '—'}}</span>
          <span>${{a.label}}</span>
        </div>
      `).join('');

      const webRow = document.getElementById('modalWebLinkRow');
      const webLink = document.getElementById('modalWebLink');
      if (d.url) {{
        webRow.style.display = 'block';
        webLink.href = d.url;
      }} else {{
        webRow.style.display = 'none';
      }}

      document.getElementById('dealerModal').style.display = 'flex';
      document.body.style.overflow = 'hidden';
    }}

    function closeDealerModal() {{
      document.getElementById('dealerModal').style.display = 'none';
      document.body.style.overflow = 'auto';
      currentModalDealer = null;
    }}

    function handleModalOverlayClick(e) {{
      if (e.target.classList.contains('modal-overlay')) {{
        closeDealerModal();
        closeFilterModal();
        closeCoordinatorModal();
        closeSiteEditModal();
        dismissInstallModal();
      }}
    }}

    function openFilterModal() {{
      document.getElementById('filterModal').style.display = 'flex';
      document.body.style.overflow = 'hidden';
    }}
    function closeFilterModal() {{
      document.getElementById('filterModal').style.display = 'none';
      document.body.style.overflow = 'auto';
    }}

    function openCoordinatorModal() {{
      document.getElementById('coordinatorModal').style.display = 'flex';
      document.body.style.overflow = 'hidden';
    }}
    function closeCoordinatorModal() {{
      document.getElementById('coordinatorModal').style.display = 'none';
      document.body.style.overflow = 'auto';
    }}

    // =========================================================================
    // PROGRESSIVE WEB APP (PWA) INSTALLATION POPUP LOGIC
    // =========================================================================
    let deferredPrompt = null;

    function setupPWA() {{
      // Service worker registration
      if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1')) {{
        navigator.serviceWorker.register('sw.js').then(reg => {{
          console.log('[BPCL PWA] Service Worker registered with scope:', reg.scope);
        }}).catch(err => {{
          console.warn('[BPCL PWA] Service Worker registration failed:', err);
        }});
      }}

      // Detect beforeinstallprompt
      window.addEventListener('beforeinstallprompt', (e) => {{
        e.preventDefault();
        deferredPrompt = e;
        console.log('[BPCL PWA] beforeinstallprompt event captured');
        
        // Show install button in header
        const btn = document.getElementById('btnHeaderInstall');
        if (btn) btn.style.display = 'inline-flex';

        // Check if user dismissed it in this session
        if (!sessionStorage.getItem('bpcl_install_dismissed')) {{
          setTimeout(() => {{
            triggerInstallPrompt();
          }}, 1200);
        }}
      }});

      window.addEventListener('appinstalled', () => {{
        console.log('[BPCL PWA] App installed successfully');
        deferredPrompt = null;
        dismissInstallModal();
        showToast('BPCL App installed on your device!');
      }});

      // Detect iOS Safari
      const isIos = /iPad|iPhone|iPod/.test(navigator.userAgent) && !window.MSStream;
      const isStandalone = window.navigator.standalone || window.matchMedia('(display-mode: standalone)').matches;

      if (isIos && !isStandalone) {{
        if (!sessionStorage.getItem('bpcl_install_dismissed')) {{
          setTimeout(() => {{
            triggerInstallPrompt();
          }}, 1500);
        }}
      }}
    }}

    function triggerInstallPrompt() {{
      const modal = document.getElementById('installModal');
      const isIos = /iPad|iPhone|iPod/.test(navigator.userAgent) && !window.MSStream;

      if (isIos) {{
        document.getElementById('androidInstallBox').style.display = 'none';
        document.getElementById('iosInstallBox').style.display = 'flex';
      }} else {{
        document.getElementById('androidInstallBox').style.display = 'flex';
        document.getElementById('iosInstallBox').style.display = 'none';
      }}

      modal.style.display = 'flex';
      document.body.style.overflow = 'hidden';
    }}

    function executePWAInstall() {{
      if (deferredPrompt) {{
        deferredPrompt.prompt();
        deferredPrompt.userChoice.then((choiceResult) => {{
          if (choiceResult.outcome === 'accepted') {{
            showToast('Installing BPCL Portal...');
          }}
          deferredPrompt = null;
          dismissInstallModal();
        }});
      }} else {{
        // Fallback for browsers where beforeinstallprompt didn't trigger
        alert('To install, tap your browser menu (⋮ or Share) and select "Add to Home Screen" or "Install App".');
        dismissInstallModal();
      }}
    }}

    function dismissInstallModal() {{
      sessionStorage.setItem('bpcl_install_dismissed', '1');
      document.getElementById('installModal').style.display = 'none';
      document.body.style.overflow = 'auto';
    }}

    // =========================================================================
    // BULLETPROOF CROSS-PLATFORM CLIPBOARD COPY
    // =========================================================================
    function copyTextToClipboard(text) {{
      return new Promise((resolve, reject) => {{
        if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {{
          navigator.clipboard.writeText(text)
            .then(() => resolve(true))
            .catch(() => {{
              fallbackCopyText(text).then(resolve).catch(reject);
            }});
          return;
        }}
        fallbackCopyText(text).then(resolve).catch(reject);
      }});
    }}

    function fallbackCopyText(text) {{
      return new Promise((resolve, reject) => {{
        try {{
          const textArea = document.createElement("textarea");
          textArea.value = text;
          textArea.style.position = "fixed";
          textArea.style.top = "0";
          textArea.style.left = "0";
          textArea.style.width = "2em";
          textArea.style.height = "2em";
          textArea.style.padding = "0";
          textArea.style.border = "none";
          textArea.style.outline = "none";
          textArea.style.boxShadow = "none";
          textArea.style.background = "transparent";
          textArea.style.opacity = "0.01";
          textArea.style.zIndex = "-1";
          textArea.setAttribute("readonly", "");
          
          document.body.appendChild(textArea);
          textArea.focus();
          textArea.select();
          textArea.setSelectionRange(0, 999999);

          const successful = document.execCommand('copy');
          document.body.removeChild(textArea);

          if (successful) resolve(true);
          else {{
            promptFallback(text);
            resolve(true);
          }}
        }} catch (err) {{
          promptFallback(text);
          resolve(true);
        }}
      }});
    }}

    function promptFallback(text) {{
      window.prompt("Copy dealer details below (Press Ctrl+C or tap and hold to copy):", text);
    }}

    function copyDealerCard() {{
      if (!currentModalDealer) return;
      const d = currentModalDealer;
      const emailLine = d.email ? `Dealer Email: ${{d.email}}\\n` : '';
      const text = `BPCL Outlet: ${{d.name}} (#${{d.id}})\\n`
        + `Sales Area: ${{d.area}} | District: ${{d.dist}}\\n`
        + `Dealer Mobile: ${{d.phone_disp}}\\n`
        + emailLine
        + `Address: ${{d.addr || d.dist}}\\n`
        + `Sales Officer: ${{d.so.name}} (${{d.so.phone_disp}})\\n`
        + `Engineering Officer: ${{d.eo.name}} (${{d.eo.phone_disp}})\\n`
        + `Directions: https://www.google.com/maps/dir/?api=1&destination=${{d.lat}},${{d.lng}}`;

      const copyBtn = document.getElementById('copyCardBtn');
      const label = document.getElementById('copyBtnLabel');

      copyTextToClipboard(text).then(() => {{
        if (label) label.textContent = '✓ Copied!';
        if (copyBtn) {{
          copyBtn.style.background = '#dcfce7';
          copyBtn.style.color = '#15803d';
          copyBtn.style.borderColor = '#86efac';
        }}
        showToast('Card copied to clipboard!');
        setTimeout(() => {{
          if (label) label.textContent = 'Copy Card';
          if (copyBtn) {{
            copyBtn.style.background = 'var(--slate-200)';
            copyBtn.style.color = 'var(--slate-800)';
            copyBtn.style.borderColor = 'transparent';
          }}
        }}, 2200);
      }});
    }}

    function shareDealerOnWhatsApp() {{
      if (!currentModalDealer) return;
      const d = currentModalDealer;
      const emailLine = d.email ? `*Dealer Email:* ${{d.email}}\\n` : '';
      const text = `*BPCL Petrol Pump Details*\\n`
        + `*Name:* ${{d.name}} (#${{d.id}})\\n`
        + `*Area:* ${{d.area}} (${{d.dist}})\\n`
        + `*Dealer Phone:* ${{d.phone_disp}}\\n`
        + emailLine
        + `*Address:* ${{d.addr || d.dist}}\\n`
        + `*Sales Officer:* ${{d.so.name}} (${{d.so.phone_disp}})\\n`
        + `*Engineering Officer:* ${{d.eo.name}} (${{d.eo.phone_disp}})\\n`
        + `*Google Maps:* https://www.google.com/maps/dir/?api=1&destination=${{d.lat}},${{d.lng}}`;

      const waUrl = `https://wa.me/?text=${{encodeURIComponent(text)}}`;
      window.open(waUrl, '_blank');
    }}

    function showToast(msg) {{
      const toast = document.getElementById('toast');
      document.getElementById('toastText').textContent = msg;
      toast.classList.add('show');
      setTimeout(() => {{
        toast.classList.remove('show');
      }}, 2500);
    }}

    // Client-side CSV export
    function exportCSV() {{
      const headers = ['ROID', 'RO Name', 'Dealer Mobile', 'Dealer Email', 'Sales Area', 'District', 'Address', 'Pincode', 'Sales Officer', 'Sales Officer Phone', 'Sales Officer Email', 'Engineering Officer', 'Engineering Officer Phone', 'Engineering Officer Email', '24x7', 'Pure for Sure', 'EV Charging', 'Latitude', 'Longitude'];
      const rows = filteredDealers.map(d => [
        `"${{d.id}}"`,
        `"${{(d.name || '').replace(/"/g, '""')}}"`,
        `"${{d.phone_disp || ''}}"`,
        `"${{d.email || ''}}"`,
        `"${{d.area || ''}}"`,
        `"${{d.dist || ''}}"`,
        `"${{(d.addr || '').replace(/"/g, '""')}}"`,
        `"${{d.pin || ''}}"`,
        `"${{(d.so.name || '').replace(/"/g, '""')}}"`,
        `"${{d.so.phone_disp || ''}}"`,
        `"${{d.so.email || ''}}"`,
        `"${{(d.eo.name || '').replace(/"/g, '""')}}"`,
        `"${{d.eo.phone_disp || ''}}"`,
        `"${{d.eo.email || ''}}"`,
        `"${{d.amen.is_24x7 ? 'Yes' : 'No'}}"`,
        `"${{d.amen.is_pfs ? 'Yes' : 'No'}}"`,
        `"${{d.amen.has_ev ? 'Yes' : 'No'}}"`,
        `"${{d.lat || ''}}"`,
        `"${{d.lng || ''}}"`
      ]);

      const csvContent = "data:text/csv;charset=utf-8," + [headers.join(','), ...rows.map(r => r.join(','))].join('\\n');
      const encodedUri = encodeURI(csvContent);
      const link = document.createElement("a");
      link.setAttribute("href", encodedUri);
      link.setAttribute("download", `bpcl_dealers_${{filteredDealers.length}}.csv`);
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      showToast(`Exported ${{filteredDealers.length}} dealers to CSV`);
    }}

    // Close modal on Escape
    window.addEventListener('keydown', (e) => {{
      if (e.key === 'Escape') {{
        closeDealerModal();
        closeFilterModal();
        closeCoordinatorModal();
        closeSiteEditModal();
        dismissInstallModal();
      }}
    }});
  </script>
</body>
</html>
"""

output_file = os.path.join(BASE_DIR, 'dealer_directory.html')
with open(output_file, 'w', encoding='utf-8') as f:
    f.write(html_template)

index_file = os.path.join(BASE_DIR, 'index.html')
with open(index_file, 'w', encoding='utf-8') as f:
    f.write(html_template)

print(f"Successfully generated standalone portal at:\n  1. {output_file}\n  2. {index_file}")
print(f"File size: {os.path.getsize(output_file)/1024:.2f} KB")
