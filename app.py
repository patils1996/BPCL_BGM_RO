"""
BPCL Belgaum Territory Dealer Portal - Flask Web Application
Provides real-time searching, interactive filtering, map views, statistics, and Excel/CSV exports.
"""

import os
import io
import json
import webbrowser
from threading import Timer
from flask import Flask, render_template, jsonify, request, send_file, Response
import pandas as pd
from data_processor import process_dealers

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXCEL_PATH = os.path.join(BASE_DIR, 'Contact details belgaum dealers.xlsx')
JSON_PATH = os.path.join(BASE_DIR, 'dealers_data.json')

# In-memory cached dealers
DEALERS_CACHE = []

def load_data(force_reload=False):
    global DEALERS_CACHE
    if not force_reload and os.path.exists(JSON_PATH):
        try:
            with open(JSON_PATH, 'r', encoding='utf-8') as f:
                DEALERS_CACHE = json.load(f)
                return DEALERS_CACHE
        except Exception as e:
            print(f"Error loading JSON cache: {e}, falling back to Excel")
    
    DEALERS_CACHE = process_dealers(EXCEL_PATH)
    try:
        with open(JSON_PATH, 'w', encoding='utf-8') as f:
            json.dump(DEALERS_CACHE, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Could not write cache file: {e}")
    return DEALERS_CACHE

# Initial data load
load_data()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/stats')
def get_stats():
    dealers = DEALERS_CACHE
    total = len(dealers)
    is_24x7 = sum(1 for d in dealers if d['amenities'].get('is_24x7'))
    is_pfs = sum(1 for d in dealers if d['amenities'].get('is_pfs'))
    has_ev = sum(1 for d in dealers if d['amenities'].get('has_ev'))
    has_air = sum(1 for d in dealers if d['amenities'].get('has_digital_air') or d['amenities'].get('has_nitrogen'))
    
    sales_areas = {}
    districts = {}
    officers = {}
    for d in dealers:
        sa = d['sales_area']
        sales_areas[sa] = sales_areas.get(sa, 0) + 1
        dist = d['district']
        districts[dist] = districts.get(dist, 0) + 1
        so = d['sales_officer']['name']
        officers[so] = officers.get(so, 0) + 1

    return jsonify({
        'total': total,
        'count_24x7': is_24x7,
        'count_pfs': is_pfs,
        'count_ev': has_ev,
        'count_air': has_air,
        'sales_areas': sales_areas,
        'districts': districts,
        'officers': officers,
        'coordinator': dealers[0]['coordinator'] if dealers else {}
    })

@app.route('/api/dealers')
def get_dealers():
    q = request.args.get('q', '').strip().lower()
    sales_area = request.args.get('sales_area', '').strip()
    district = request.args.get('district', '').strip()
    officer = request.args.get('officer', '').strip()
    is_24x7 = request.args.get('is_24x7', '').lower() == 'true'
    is_pfs = request.args.get('is_pfs', '').lower() == 'true'
    has_ev = request.args.get('has_ev', '').lower() == 'true'
    has_toilet = request.args.get('has_toilet', '').lower() == 'true'
    has_air = request.args.get('has_air', '').lower() == 'true'
    accepts_upi = request.args.get('accepts_upi', '').lower() == 'true'

    results = []
    for d in DEALERS_CACHE:
        # Search query check
        if q:
            match_str = f"{d['id']} {d['name']} {d['phone']} {d['address']} {d['district']} {d['sales_area']} {d['sales_officer']['name']} {d['pincode']}".lower()
            if q not in match_str:
                continue
                
        if sales_area and d['sales_area'] != sales_area:
            continue
            
        if district and d['district'] != district:
            continue
            
        if officer and d['sales_officer']['name'] != officer:
            continue
            
        amen = d['amenities']
        if is_24x7 and not amen.get('is_24x7'):
            continue
        if is_pfs and not amen.get('is_pfs'):
            continue
        if has_ev and not amen.get('has_ev'):
            continue
        if has_toilet and not amen.get('has_toilet'):
            continue
        if has_air and not (amen.get('has_digital_air') or amen.get('has_nitrogen')):
            continue
        if accepts_upi and not amen.get('accepts_upi'):
            continue

        results.append(d)

    return jsonify({
        'total': len(results),
        'dealers': results
    })

@app.route('/api/dealer/<int:roid>')
def get_dealer(roid):
    for d in DEALERS_CACHE:
        if d['id'] == roid:
            return jsonify(d)
    return jsonify({'error': 'Dealer not found'}), 404

@app.route('/api/reload', methods=['POST'])
def reload_data():
    try:
        dealers = load_data(force_reload=True)
        return jsonify({'status': 'ok', 'count': len(dealers)})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/export')
def export_dealers():
    fmt = request.args.get('format', 'csv').lower()
    q = request.args.get('q', '').strip().lower()
    sales_area = request.args.get('sales_area', '').strip()
    district = request.args.get('district', '').strip()
    officer = request.args.get('officer', '').strip()

    filtered = []
    for d in DEALERS_CACHE:
        if q:
            match_str = f"{d['id']} {d['name']} {d['phone']} {d['address']} {d['district']} {d['sales_area']} {d['sales_officer']['name']}".lower()
            if q not in match_str:
                continue
        if sales_area and d['sales_area'] != sales_area:
            continue
        if district and d['district'] != district:
            continue
        if officer and d['sales_officer']['name'] != officer:
            continue

        prices_str = ", ".join([f"{k}: ₹{v}" for k, v in d['prices'].items()])
        products_str = ", ".join(d['products'])

        filtered.append({
            'ROID': d['id'],
            'RO Name': d['name'],
            'Dealer Phone': d['phone_display'],
            'Sales Area': d['sales_area'],
            'District': d['district'],
            'Address': d['address'],
            'Pincode': d['pincode'],
            'Sales Officer': d['sales_officer']['name'],
            'Sales Officer Phone': d['sales_officer']['phone_display'],
            'Sales Officer Email': d['sales_officer']['email'],
            '24x7': 'Yes' if d['amenities'].get('is_24x7') else 'No',
            'Pure for Sure': 'Yes' if d['amenities'].get('is_pfs') else 'No',
            'EV Charging': 'Yes' if d['amenities'].get('has_ev') else 'No',
            'Restroom': 'Yes' if d['amenities'].get('has_toilet') else 'No',
            'Digital/Nitrogen Air': 'Yes' if (d['amenities'].get('has_digital_air') or d['amenities'].get('has_nitrogen')) else 'No',
            'Products': products_str,
            'Prices': prices_str,
            'Latitude': d['lat'],
            'Longitude': d['lng'],
            'Website': d['website']
        })

    df_out = pd.DataFrame(filtered)

    if fmt == 'xlsx' or fmt == 'excel':
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df_out.to_excel(writer, index=False, sheet_name='Dealers')
        output.seek(0)
        return send_file(
            output,
            download_name='bpcl_belgaum_dealers.xlsx',
            as_attachment=True,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
    else:
        csv_data = df_out.to_csv(index=False)
        return Response(
            csv_data,
            mimetype="text/csv",
            headers={"Content-disposition": "attachment; filename=bpcl_belgaum_dealers.csv"}
        )

def open_browser():
    webbrowser.open('http://127.0.0.1:5000')

if __name__ == '__main__':
    # Auto open browser after 1.5 seconds
    Timer(1.5, open_browser).start()
    print("\n" + "="*60)
    print(" BPCL Belgaum Territory Dealer Portal")
    print(" Running at: http://127.0.0.1:5000")
    print(" Press Ctrl+C to stop.")
    print("="*60 + "\n")
    app.run(host='127.0.0.1', port=5000, debug=False)
