import os
import json
from playwright.sync_api import sync_playwright

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SVG_PATH = os.path.join(BASE_DIR, 'bpcl_logo.svg')

with open(SVG_PATH, 'r', encoding='utf-8') as f:
    raw_svg = f.read()

# Ensure viewBox is present
if 'viewBox' not in raw_svg:
    svg_with_viewbox = raw_svg.replace('width="213.015" height="266.817"', 'viewBox="0 0 213.015 266.817" width="100%" height="100%"')
else:
    svg_with_viewbox = raw_svg

# Overwrite bpcl_logo.svg with proper viewBox so it renders everywhere perfectly
with open(SVG_PATH, 'w', encoding='utf-8') as f:
    f.write(svg_with_viewbox)

def render_icons():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        
        def get_html(size):
            # Create a premium icon with navy background, crisp white rounded square container, and the full official BPCL logo centered
            corner = int(size * 0.22)
            card_pad = int(size * 0.08)
            card_size = size - 2 * card_pad
            inner_pad = int(size * 0.06)
            return f"""<!DOCTYPE html>
            <html>
            <head>
              <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{
                  width: {size}px;
                  height: {size}px;
                  background: #002b66;
                  display: flex;
                  align-items: center;
                  justify-content: center;
                  overflow: hidden;
                }}
                .app-icon {{
                  width: {card_size}px;
                  height: {card_size}px;
                  background: #ffffff;
                  border-radius: {corner}px;
                  display: flex;
                  align-items: center;
                  justify-content: center;
                  padding: {inner_pad}px;
                  box-shadow: 0 4px 16px rgba(0,0,0,0.3);
                }}
                .svg-wrap {{
                  width: 100%;
                  height: 100%;
                  display: flex;
                  align-items: center;
                  justify-content: center;
                }}
                svg {{
                  width: 100%;
                  height: 100%;
                  object-fit: contain;
                }}
              </style>
            </head>
            <body>
              <div class="app-icon">
                <div class="svg-wrap">
                  {svg_with_viewbox}
                </div>
              </div>
            </body>
            </html>"""

        sizes = [
            ('icon-192.png', 192),
            ('icon-512.png', 512),
            ('apple-touch-icon.png', 180),
            ('favicon.png', 64)
        ]

        for filename, size in sizes:
            page = browser.new_page(viewport={"width": size, "height": size})
            page.set_content(get_html(size))
            target_path = os.path.join(BASE_DIR, filename)
            page.screenshot(path=target_path)
            print(f"Generated {filename} ({size}x{size})")
            page.close()

        browser.close()

if __name__ == '__main__':
    render_icons()
