"""
Generates the single universal QR code for BPCL Belgaum Territory Dealer Directory.
When scanned from any retail outlet, it opens the live app with ?scan=1 which
automatically captures GPS Lat/Long, matches the nearest outlet, and opens its details.
"""
import io
import os
import base64
import qrcode
from PIL import Image, ImageDraw, ImageFont
import cv2
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCAN_URL = "https://patils1996.github.io/BPCL_BGM_RO/?scan=1"

def load_font(size, bold=False):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def generate_qr_image(url, box_size=14, border=3, fill_color="#002b66"):
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=box_size,
        border=border,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color=fill_color, back_color="white").convert("RGBA")
    return img

def overlay_center_pin(qr_img):
    pin_path = os.path.join(BASE_DIR, "icon-192.png")
    if not os.path.exists(pin_path):
        pin_path = os.path.join(BASE_DIR, "ro_pin.png")
    if not os.path.exists(pin_path):
        return qr_img

    badge = Image.open(pin_path).convert("RGBA")
    qw, qh = qr_img.size
    target = int(qw * 0.19)

    # White rounded square pad with thin gold border for maximum scan reliability
    pad = target + 18
    cx, cy = qw // 2, qh // 2
    overlay = qr_img.copy()
    draw = ImageDraw.Draw(overlay)
    draw.rounded_rectangle(
        [cx - pad // 2, cy - pad // 2, cx + pad // 2, cy + pad // 2],
        radius=14,
        fill=(255, 255, 255, 255),
        outline=(253, 184, 19, 255),
        width=4,
    )

    badge.thumbnail((target - 4, target - 4), Image.Resampling.LANCZOS)
    bw, bh = badge.size
    overlay.paste(badge, (cx - bw // 2, cy - bh // 2), badge)
    return overlay

def build_printable_card(qr_img):
    W, H = 900, 1180
    card = Image.new("RGBA", (W, H), (241, 245, 249, 255))
    draw = ImageDraw.Draw(card)

    # Outer white card with rounded corners & subtle border
    margin = 36
    draw.rounded_rectangle(
        [margin, margin, W - margin, H - margin],
        radius=32,
        fill=(255, 255, 255, 255),
        outline=(203, 213, 225, 255),
        width=3,
    )

    # Header navy band
    header_h = 215
    draw.rounded_rectangle(
        [margin, margin, W - margin, margin + header_h],
        radius=32,
        fill=(0, 43, 102, 255),
    )
    # Square off bottom corners of header band
    draw.rectangle(
        [margin, margin + header_h - 40, W - margin, margin + header_h],
        fill=(0, 43, 102, 255),
    )
    # Gold accent bar
    draw.rectangle(
        [margin, margin + header_h, W - margin, margin + header_h + 10],
        fill=(253, 184, 19, 255),
    )

    # Header BPCL emblem
    logo_path = os.path.join(BASE_DIR, "icon-192.png")
    text_x = margin + 48
    if os.path.exists(logo_path):
        logo = Image.open(logo_path).convert("RGBA")
        box_size = 128
        logo.thumbnail((box_size - 20, box_size - 20), Image.Resampling.LANCZOS)
        lx = margin + 44
        ly = margin + (header_h - box_size) // 2
        draw.rounded_rectangle(
            [lx, ly, lx + box_size, ly + box_size],
            radius=24,
            fill=(255, 255, 255, 255),
            outline=(253, 184, 19, 255),
            width=4,
        )
        logo_x = lx + (box_size - logo.width) // 2
        logo_y = ly + (box_size - logo.height) // 2
        card.paste(logo, (logo_x, logo_y), logo)
        text_x = lx + box_size + 32

    f_title = load_font(44, bold=True)
    f_sub = load_font(26, bold=False)
    f_badge = load_font(19, bold=True)
    f_body = load_font(28, bold=True)
    f_small = load_font(22, bold=False)
    f_url = load_font(19, bold=False)

    draw.text((text_x, margin + 48), "Bharat Petroleum", fill=(255, 255, 255, 255), font=f_title)
    draw.text((text_x, margin + 105), "Belgaum Territory • Site Locator", fill=(226, 232, 240, 255), font=f_sub)
    # Pill dynamically sized to text
    pill_y = margin + 148
    pill_label = "UNIVERSAL SITE QR"
    pb = draw.textbbox((0, 0), pill_label, font=f_badge)
    pill_w = (pb[2] - pb[0]) + 28
    draw.rounded_rectangle([text_x, pill_y, text_x + pill_w, pill_y + 34], radius=8, fill=(253, 184, 19, 255))
    draw.text((text_x + 14, pill_y + 5), pill_label, fill=(0, 43, 102, 255), font=f_badge)

    # Instruction heading
    inst_y = margin + header_h + 38
    heading = "Scan at Any Site for Instant Details"
    bbox = draw.textbbox((0, 0), heading, font=f_body)
    hx = (W - (bbox[2] - bbox[0])) // 2
    draw.text((hx, inst_y), heading, fill=(15, 23, 42, 255), font=f_body)

    sub_text = "Auto-matches your current GPS Lat/Long to 410+ Outlets"
    sbbox = draw.textbbox((0, 0), sub_text, font=f_small)
    sx = (W - (sbbox[2] - sbbox[0])) // 2
    draw.text((sx, inst_y + 42), sub_text, fill=(71, 85, 105, 255), font=f_small)

    # QR frame
    qr_size = 530
    qr_resized = qr_img.resize((qr_size, qr_size), Image.Resampling.NEAREST)
    qx = (W - qr_size) // 2
    qy = inst_y + 108
    frame_pad = 18
    draw.rounded_rectangle(
        [qx - frame_pad, qy - frame_pad, qx + qr_size + frame_pad, qy + qr_size + frame_pad],
        radius=22,
        fill=(255, 255, 255, 255),
        outline=(0, 68, 168, 255),
        width=5,
    )
    card.paste(qr_resized, (qx, qy), qr_resized)

    # Steps row
    steps_y = qy + qr_size + 46
    steps_text = "1. Scan QR   •   2. Allow GPS   •   3. View Site Details"
    stbbox = draw.textbbox((0, 0), steps_text, font=f_small)
    stx = (W - (stbbox[2] - stbbox[0])) // 2
    draw.text((stx, steps_y), steps_text, fill=(0, 68, 168, 255), font=f_small)

    # Footer separator & URL
    foot_y = steps_y + 52
    draw.line([margin + 50, foot_y, W - margin - 50, foot_y], fill=(226, 232, 240, 255), width=2)
    url_bbox = draw.textbbox((0, 0), SCAN_URL, font=f_url)
    ux = (W - (url_bbox[2] - url_bbox[0])) // 2
    draw.text((ux, foot_y + 20), SCAN_URL, fill=(100, 116, 139, 255), font=f_url)

    note = "RO Details • Dealer • Sales Officer • Engg Officer • Navigate"
    nbbox = draw.textbbox((0, 0), note, font=f_url)
    nx = (W - (nbbox[2] - nbbox[0])) // 2
    draw.text((nx, foot_y + 52), note, fill=(148, 163, 184, 255), font=f_url)

    return card.convert("RGB")

def verify_qr(path):
    img = cv2.imread(path)
    detector = cv2.QRCodeDetector()
    data, bbox, _ = detector.detectAndDecode(img)
    return data

def main():
    qr_raw = generate_qr_image(SCAN_URL, box_size=14, border=3, fill_color="#002b66")
    qr_with_logo = overlay_center_pin(qr_raw)

    bare_path = os.path.join(BASE_DIR, "bpcl_site_qr_bare.png")
    card_path = os.path.join(BASE_DIR, "bpcl_site_locator_qr.png")

    # Verify QR with logo first; fall back to pure QR if detector struggles
    qr_with_logo.convert("RGB").save(bare_path, optimize=True)
    decoded_bare = verify_qr(bare_path)
    if decoded_bare != SCAN_URL:
        print("Center logo affected detector, using clean QR for maximum compatibility.")
        qr_final = qr_raw
        qr_final.convert("RGB").save(bare_path, optimize=True)
        decoded_bare = verify_qr(bare_path)
    else:
        qr_final = qr_with_logo

    print(f"Bare QR decoded: {decoded_bare}")

    card = build_printable_card(qr_final)
    card.save(card_path, optimize=True)
    decoded_card = verify_qr(card_path)
    print(f"Printable card decoded: {decoded_card}")

    # Compact base64 for embedding offline in HTML app
    card_preview = card.copy()
    card_preview.thumbnail((600, 787), Image.Resampling.LANCZOS)
    buf_card = io.BytesIO()
    card_preview.save(buf_card, format="PNG", optimize=True)
    card_b64 = base64.b64encode(buf_card.getvalue()).decode("ascii")

    qr_small = qr_final.convert("RGB").copy()
    qr_small.thumbnail((420, 420), Image.Resampling.NEAREST)
    buf_bare = io.BytesIO()
    qr_small.save(buf_bare, format="PNG", optimize=True)
    bare_b64 = base64.b64encode(buf_bare.getvalue()).decode("ascii")

    assets_path = os.path.join(BASE_DIR, "qr_assets.py")
    with open(assets_path, "w", encoding="utf-8") as f:
        f.write("# Auto-generated universal BPCL Site Locator QR code assets\n")
        f.write(f'SITE_QR_URL = "{SCAN_URL}"\n')
        f.write(f'SITE_QR_BARE_B64 = "{bare_b64}"\n')
        f.write(f'SITE_QR_CARD_B64 = "{card_b64}"\n')

    print(f"Saved {bare_path} ({os.path.getsize(bare_path)/1024:.1f} KB)")
    print(f"Saved {card_path} ({os.path.getsize(card_path)/1024:.1f} KB)")
    print(f"Saved {assets_path} (card b64: {len(card_b64)} chars)")

if __name__ == "__main__":
    main()
