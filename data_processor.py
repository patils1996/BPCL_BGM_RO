"""
BPCL Belgaum Territory Dealer Data Processor
Reads 'Contact details belgaum dealers.xlsx' and outputs structured, clean dealer records.
Updated with Dealer Email, Engineering Officer Email, and Territory Manager details.
"""

import os
import json
import re
import pandas as pd
import numpy as np

DISTRICT_MAP = {
    'BELGAU': 'Belgaum (Belagavi)',
    'BELGAUM': 'Belgaum (Belagavi)',
    'DHARWA': 'Dharwad',
    'DHARWAD': 'Dharwad',
    'BAGALK': 'Bagalkot',
    'BAGALKOT': 'Bagalkot',
    'HAVERI': 'Haveri',
    'GADAG': 'Gadag',
}

SALES_OFFICER_DISPLAY = {
    'doreswamy d': 'Doreswamy D',
    'DORESWAMY D': 'Doreswamy D',
    'Doreswamy d': 'Doreswamy D',
    'jaydip': 'Jaydip Chauhan',
    'JAYDIP': 'Jaydip Chauhan',
    'Spandan': 'Spandan J Patkar',
    'SPANDAN': 'Spandan J Patkar',
    'VINIT ATMARAM SAKHARE': 'Vinit Atmaram Sakhare',
    'SAIGIRIDHAR K': 'Saigiridhar K',
    'MUTHUKUMAR M': 'Muthukumar M',
}

def clean_phone(val):
    if pd.isna(val) or val is None or val == '' or str(val).strip().lower() in ('nan', 'none', 'null', 'no'):
        return ""
    try:
        f = float(val)
        if f > 0:
            s = str(int(f))
            if s == '123456789':
                return ""
            if len(s) == 10:
                return s
            elif len(s) > 10 and s.startswith('91') and len(s) == 12:
                return s[2:]
            return s
    except Exception:
        pass
    cleaned = re.sub(r'[^0-9]', '', str(val))
    if cleaned == '123456789':
        return ""
    if len(cleaned) == 12 and cleaned.startswith('91'):
        return cleaned[2:]
    return cleaned[:10] if len(cleaned) >= 10 else cleaned

def clean_str(val, default=""):
    if pd.isna(val) or val is None:
        return default
    s = str(val).strip()
    return default if s.lower() in ('nan', 'none', 'null') else s

def clean_bool(val):
    if pd.isna(val) or val is None:
        return False
    s = str(val).strip().lower()
    return s in ('yes', '1', '1.0', 'true', 'y')

def format_phone_display(phone):
    if not phone or len(phone) < 10:
        return ""
    return f"+91 {phone[:5]} {phone[5:]}"

def clean_address(addr1, addr2, addr3):
    parts = []
    for p in [addr1, addr2, addr3]:
        s = clean_str(p)
        if s and s.upper() != 'BHARAT PETROLEUM DEALERS':
            parts.append(s)
    if not parts:
        for p in [addr1, addr2, addr3]:
            s = clean_str(p)
            if s:
                parts.append(s)
    joined = ", ".join(parts)
    cleaned = re.sub(r'[,;\s]*,[,;\s]*', ', ', joined)
    return cleaned.strip(' ,')

def parse_prices(val):
    if pd.isna(val) or not val or str(val).strip().lower() in ('no', 'nan'):
        return {}
    s = str(val).strip().strip('[]')
    prices = {}
    for part in s.split(','):
        if ':' in part:
            k, v = part.split(':', 1)
            prices[k.strip()] = v.strip()
    return prices

def parse_products(val):
    if pd.isna(val) or not val or str(val).strip().lower() in ('no', 'nan'):
        return []
    s = str(val).strip().strip('[]')
    return [p.strip() for p in s.split(',') if p.strip()]

def process_dealers(excel_path='Contact details belgaum dealers.xlsx'):
    df = pd.read_excel(excel_path)
    
    # Filter only actual dealer records (first 410 rows, non-null RO Name and Roid)
    df_dealers = df[df['RO Name'].notna() & df['Roid'].notna()].copy()
    df_dealers = df_dealers[~df_dealers['RO Name'].astype(str).str.contains('Applied filters', case=False)]

    records = []
    for idx, row in df_dealers.iterrows():
        try:
            roid = int(float(row['Roid']))
        except Exception:
            roid = str(row['Roid']).strip()

        ro_name = clean_str(row.get('RO Name'))
        dealer_phone = clean_phone(row.get('Additional phones'))
        dealer_email = clean_str(row.get('DealerEmail'), '')
        
        raw_district = clean_str(row.get('Sub-locality(district)'))
        district = DISTRICT_MAP.get(raw_district.upper(), raw_district or 'Belgaum (Belagavi)')
        
        sales_area = clean_str(row.get('Sales Area'), 'Unassigned')
        full_address = clean_address(row.get('Address line 1'), row.get('Address line 2'), row.get('Address line 3'))
            
        pincode = ""
        try:
            if pd.notna(row.get('postalcode')):
                pincode = str(int(float(row.get('postalcode'))))
        except Exception:
            pincode = clean_str(row.get('postalcode'))
            
        try:
            lat = float(row.get('latitude')) if pd.notna(row.get('latitude')) else None
            lng = float(row.get('longitude')) if pd.notna(row.get('longitude')) else None
        except Exception:
            lat, lng = None, None
            
        # Sales Officer
        raw_so_name = clean_str(row.get('sales_officer_name'), 'Sales Officer')
        so_name = SALES_OFFICER_DISPLAY.get(raw_so_name, raw_so_name.title())
        so_phone = clean_phone(row.get('sales_officer_phone'))
        so_email = clean_str(row.get('sales_officer_email'))
        
        # Engineering Officer
        raw_eo_name = clean_str(row.get('Engineering_officer_name'), '')
        eo_name = raw_eo_name.strip().title() if raw_eo_name else 'Unassigned'
        eo_phone = clean_phone(row.get('Engineering_officer_phone'))
        eo_email = clean_str(row.get('Engineering_officer_email'), '')
        
        # Territory Coordinator
        tc_name = clean_str(row.get('TerritoryCoordinator'), 'Rohit Gangwar').title()
        tc_phone = clean_phone(row.get('TerritoryCoordinatorPhone')) or '9909022880'
        tc_email = clean_str(row.get('TerritoryCoordinatorEmail'), 'rohitgangwar@bharatpetroleum.in')
        
        # Territory Manager
        tm_name = clean_str(row.get('TerritoryManager'), 'Neeraj Jain').title()
        tm_phone = clean_phone(row.get('TerritoryManagerPhone')) or '9414047253'
        tm_email = clean_str(row.get('TerritoryManagerEmail'), 'neerajjain@bharatpetroleum.in')
        
        products = parse_products(row.get('Offer Product'))
        prices = parse_prices(row.get('product_price'))
        
        # Amenities
        is_24x7 = clean_bool(row.get('24x7'))
        is_pfs = clean_bool(row.get('Is Pure for Sure?')) or clean_bool(row.get('PFS'))
        has_ev = clean_bool(row.get('EV Charging'))
        has_toilet = clean_bool(row.get('Amenities: Toilet (has_restroom)'))
        has_nitrogen = clean_bool(row.get('Has Nitrogen Air?'))
        has_digital_air = clean_bool(row.get('Calibrated Digital Air'))
        has_mak_lubes = clean_bool(row.get('Has a MAK Lubes Store?')) or clean_bool(row.get('MAKQuick Oil Change'))
        has_free_water = clean_bool(row.get('Offerings: Free water refills (has_free_water_refills)'))
        has_parking = clean_bool(row.get('Parking: Free parking lot (has_parking_lot_free)'))
        accepts_upi = clean_bool(row.get('UPI'))
        accepts_cards = clean_bool(row.get('Payments: Credit cards (pay_credit_card)')) or clean_bool(row.get('Payments: Debit cards (pay_debit_card)'))
        has_smart_fleet = clean_bool(row.get('Smart Fleet'))
        
        website = clean_str(row.get('Website'))

        item = {
            'id': roid,
            'name': ro_name,
            'phone': dealer_phone,
            'phone_display': format_phone_display(dealer_phone) or "Contact Sales Officer",
            'has_phone': bool(dealer_phone and len(dealer_phone) >= 10),
            'email': dealer_email,
            'sales_area': sales_area,
            'district': district,
            'raw_district': raw_district,
            'locality': clean_str(row.get('locality'), 'Belgaum'),
            'address': full_address,
            'pincode': pincode,
            'lat': lat,
            'lng': lng,
            'sales_officer': {
                'name': so_name,
                'phone': so_phone,
                'phone_display': format_phone_display(so_phone) or "N/A",
                'email': so_email
            },
            'engineering_officer': {
                'name': eo_name,
                'phone': eo_phone,
                'phone_display': format_phone_display(eo_phone) or "N/A",
                'email': eo_email
            },
            'coordinator': {
                'name': tc_name,
                'phone': tc_phone,
                'phone_display': format_phone_display(tc_phone),
                'email': tc_email
            },
            'manager': {
                'name': tm_name,
                'phone': tm_phone,
                'phone_display': format_phone_display(tm_phone),
                'email': tm_email
            },
            'products': products,
            'prices': prices,
            'amenities': {
                'is_24x7': is_24x7,
                'is_pfs': is_pfs,
                'has_ev': has_ev,
                'has_toilet': has_toilet,
                'has_nitrogen': has_nitrogen,
                'has_digital_air': has_digital_air,
                'has_mak_lubes': has_mak_lubes,
                'has_free_water': has_free_water,
                'has_parking': has_parking,
                'accepts_upi': accepts_upi,
                'accepts_cards': accepts_cards,
                'has_smart_fleet': has_smart_fleet
            },
            'website': website
        }
        records.append(item)
        
    return records

if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.abspath(__file__))
    excel_file = os.path.join(base_dir, 'Contact details belgaum dealers.xlsx')
    dealers = process_dealers(excel_file)
    print(f"Processed {len(dealers)} dealers successfully.")
    out_file = os.path.join(base_dir, 'dealers_data.json')
    with open(out_file, 'w', encoding='utf-8') as f:
        json.dump(dealers, f, indent=2, ensure_ascii=False)
    print(f"Saved to {out_file}")
