"""
Padmasree & Thread — DST Embroidery to PNG Converter
Converts all .DST files in the design folders to PNG images.
Also generates a basic portfolio.html for browsing.
"""

import os
import sys
import math
from pathlib import Path
from pyembroidery import read
from PIL import Image, ImageDraw, ImageFont

# --- Configuration ---
BASE_DIR = Path(__file__).parent / "designs"
OUTPUT_DIR = Path(__file__).parent / "portfolio_images"
IMG_SIZE = 800  # px, square
PADDING = 40    # px border padding
LINE_WIDTH = 2
BACKGROUND_COLOR = (26, 26, 26)  # Near-black to match boutique dark theme

# Royal Gold thread colors to match boutique branding
THREAD_COLORS = [
    (255, 215, 0),    # Gold
    (184, 134, 11),   # Dark Goldenrod
    (218, 165, 32),   # Goldenrod
    (205, 133, 63),   # Peru
    (139, 69, 19),    # Saddle Brown
    (210, 105, 30),   # Chocolate
    (244, 164, 96),   # Sandy Brown
    (222, 184, 135),  # Burlywood
    (255, 222, 173),  # Navajo White
    (255, 228, 181),  # Moccasin
]


def get_stitch_bounds(stitches):
    """Get the bounding box of all stitches."""
    min_x = min_y = float('inf')
    max_x = max_y = float('-inf')

    for s in stitches:
        x, y = s[0], s[1]
        min_x = min(min_x, x)
        min_y = min(min_y, y)
        max_x = max(max_x, x)
        max_y = max(max_y, y)

    return min_x, min_y, max_x, max_y


def convert_dst_to_png(dst_path, png_path):
    """Convert a single DST file to a PNG image."""
    try:
        pattern = read(str(dst_path))

        if not pattern or not pattern.stitches:
            print(f"  WARNING: No stitch data in {dst_path.name}")
            return False

        stitches = pattern.stitches
        min_x, min_y, max_x, max_y = get_stitch_bounds(stitches)

        # Calculate scale to fit within image with padding
        design_width = max_x - min_x
        design_height = max_y - min_y

        if design_width == 0 or design_height == 0:
            print(f"  WARNING: Zero-dimension design in {dst_path.name}")
            return False

        available = IMG_SIZE - 2 * PADDING
        scale = min(available / design_width, available / design_height)

        # Center the design
        scaled_w = design_width * scale
        scaled_h = design_height * scale
        offset_x = (IMG_SIZE - scaled_w) / 2
        offset_y = (IMG_SIZE - scaled_h) / 2

        # Create image
        img = Image.new('RGB', (IMG_SIZE, IMG_SIZE), BACKGROUND_COLOR)
        draw = ImageDraw.Draw(img)

        # Draw stitches — using pyembroidery command constants:
        # STITCH=0, MOVE=1, TRIM=2, STOP=3, END=4, COLOR_CHANGE=5
        color_idx = 0
        current_color = THREAD_COLORS[0]
        prev_x = prev_y = None

        for stitch in stitches:
            x = (stitch[0] - min_x) * scale + offset_x
            y = (stitch[1] - min_y) * scale + offset_y
            cmd = stitch[2]

            # Color change command (pyembroidery: COLOR_CHANGE = 5)
            if cmd == 5:
                color_idx = (color_idx + 1) % len(THREAD_COLORS)
                current_color = THREAD_COLORS[color_idx]
                prev_x = prev_y = None
                continue

            # End command (pyembroidery: END = 4)
            if cmd == 4:
                break

            # Move/jump/trim — reposition without drawing (MOVE=1, TRIM=2, STOP=3)
            if cmd in (1, 2, 3):
                prev_x, prev_y = x, y
                continue

            # Normal stitch (cmd == 0)
            if prev_x is not None and prev_y is not None:
                draw.line([(prev_x, prev_y), (x, y)], fill=current_color, width=LINE_WIDTH)

            prev_x, prev_y = x, y

        # Save
        png_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(str(png_path), 'PNG')
        return True

    except Exception as e:
        print(f"  ERROR converting {dst_path.name}: {e}")
        return False


def natural_sort_key(s):
    """Sort H1, H2, ..., H10, H11, ... naturally instead of H1, H10, H11, ..., H2."""
    import re
    parts = re.split(r'(\d+)', str(s))
    return [int(p) if p.isdigit() else p.lower() for p in parts]


def generate_portfolio_html(output_dir, designs):
    """Generate an iPad-friendly HTML portfolio page."""

    # Sort design numbers naturally
    sorted_designs = sorted(designs.keys(), key=natural_sort_key)

    # Build design cards HTML
    cards_html = ""
    for design_id in sorted_designs:
        parts = designs[design_id]
        sorted_parts = sorted(parts, key=lambda p: natural_sort_key(p['name']))

        images_html = ""
        for part in sorted_parts:
            rel_path = f"portfolio_images/{design_id}/{part['filename']}"
            images_html += f'''
                <div class="part-card">
                    <img src="{rel_path}" alt="{design_id} - {part['name']}" loading="lazy" onclick="openLightbox(this.src, '{design_id} — {part['name']}')">
                    <div class="part-label">{part['name']}</div>
                </div>'''

        cards_html += f'''
        <div class="design-card" data-design="{design_id.lower()}">
            <div class="design-header" onclick="toggleDesign(this)">
                <h2>{design_id}</h2>
                <a class="customize-btn" href="designer.html?design={design_id}" onclick="event.stopPropagation()">Customize Colors</a>
                <span class="part-count">{len(parts)} part{'s' if len(parts) != 1 else ''}</span>
                <span class="chevron">&#x25BC;</span>
            </div>
            <div class="design-parts">{images_html}
            </div>
        </div>'''

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=yes">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <title>Padmasree & Thread — Embroidery Portfolio</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            -webkit-tap-highlight-color: transparent;
        }}

        body {{
            font-family: 'Outfit', -apple-system, BlinkMacSystemFont, sans-serif;
            background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
            min-height: 100vh;
            color: #e0e0e0;
        }}

        /* ===== Header ===== */
        .header {{
            background: rgba(255,255,255,0.05);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border-bottom: 1px solid rgba(255,255,255,0.08);
            padding: 24px 20px 16px;
            position: sticky;
            top: 0;
            z-index: 100;
        }}

        .header h1 {{
            font-size: 1.6rem;
            font-weight: 700;
            background: linear-gradient(135deg, #f093fb, #f5576c, #fda085);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            text-align: center;
            margin-bottom: 4px;
        }}

        .header .subtitle {{
            text-align: center;
            font-size: 0.85rem;
            color: rgba(255,255,255,0.5);
            font-weight: 300;
        }}

        /* ===== Search ===== */
        .search-bar {{
            max-width: 500px;
            margin: 16px auto 0;
            position: relative;
        }}

        .search-bar input {{
            width: 100%;
            padding: 14px 20px 14px 48px;
            border-radius: 16px;
            border: 1px solid rgba(255,255,255,0.12);
            background: rgba(255,255,255,0.08);
            color: #fff;
            font-size: 1rem;
            font-family: inherit;
            outline: none;
            transition: all 0.3s ease;
        }}

        .search-bar input::placeholder {{
            color: rgba(255,255,255,0.35);
        }}

        .search-bar input:focus {{
            border-color: rgba(240, 147, 251, 0.5);
            background: rgba(255,255,255,0.12);
            box-shadow: 0 0 20px rgba(240, 147, 251, 0.15);
        }}

        .search-icon {{
            position: absolute;
            left: 16px;
            top: 50%;
            transform: translateY(-50%);
            font-size: 1.2rem;
            opacity: 0.4;
        }}

        .result-count {{
            text-align: center;
            margin-top: 10px;
            font-size: 0.8rem;
            color: rgba(255,255,255,0.4);
        }}

        /* ===== Main ===== */
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px 16px 100px;
        }}

        /* ===== Design Card ===== */
        .design-card {{
            background: rgba(255,255,255,0.06);
            border-radius: 20px;
            margin-bottom: 16px;
            border: 1px solid rgba(255,255,255,0.08);
            overflow: hidden;
            transition: all 0.3s ease;
        }}

        .design-card.hidden {{
            display: none;
        }}

        .design-header {{
            display: flex;
            align-items: center;
            padding: 18px 22px;
            cursor: pointer;
            user-select: none;
            -webkit-user-select: none;
            transition: background 0.2s ease;
        }}

        .design-header:hover {{
            background: rgba(255,255,255,0.04);
        }}

        .design-header:active {{
            background: rgba(255,255,255,0.08);
        }}

        .design-header h2 {{
            font-size: 1.35rem;
            font-weight: 600;
            color: #fff;
            flex: 1;
        }}

        .part-count {{
            font-size: 0.8rem;
            color: rgba(255,255,255,0.4);
            background: rgba(255,255,255,0.08);
            padding: 4px 12px;
            border-radius: 20px;
            margin-right: 12px;
        }}

        .customize-btn {{
            font-size: 0.78rem;
            font-weight: 600;
            font-family: inherit;
            color: #fff;
            background: linear-gradient(135deg, #f093fb, #f5576c);
            padding: 6px 14px;
            border-radius: 20px;
            text-decoration: none;
            margin-right: 8px;
            transition: transform 0.2s, box-shadow 0.2s;
            white-space: nowrap;
        }}

        .customize-btn:active {{
            transform: scale(0.95);
        }}

        .chevron {{
            font-size: 0.8rem;
            color: rgba(255,255,255,0.3);
            transition: transform 0.3s ease;
        }}

        .design-card.expanded .chevron {{
            transform: rotate(180deg);
        }}

        /* ===== Parts Grid ===== */
        .design-parts {{
            display: none;
            grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
            gap: 14px;
            padding: 0 18px 18px;
        }}

        .design-card.expanded .design-parts {{
            display: grid;
        }}

        .part-card {{
            background: rgba(255,255,255,0.05);
            border-radius: 14px;
            overflow: hidden;
            border: 1px solid rgba(255,255,255,0.06);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }}

        .part-card:active {{
            transform: scale(0.97);
        }}

        .part-card img {{
            width: 100%;
            aspect-ratio: 1;
            object-fit: contain;
            background: #fff;
            display: block;
            cursor: pointer;
            border-radius: 14px 14px 0 0;
        }}

        .part-label {{
            padding: 10px 12px;
            font-size: 0.85rem;
            font-weight: 500;
            text-align: center;
            color: rgba(255,255,255,0.7);
            text-transform: capitalize;
        }}

        /* ===== Lightbox ===== */
        .lightbox {{
            display: none;
            position: fixed;
            inset: 0;
            z-index: 1000;
            background: rgba(0,0,0,0.92);
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
            flex-direction: column;
            align-items: center;
            justify-content: center;
        }}

        .lightbox.active {{
            display: flex;
        }}

        .lightbox img {{
            max-width: 90vw;
            max-height: 75vh;
            border-radius: 12px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.5);
            background: #fff;
        }}

        .lightbox-title {{
            color: #fff;
            font-size: 1.2rem;
            font-weight: 500;
            margin-top: 20px;
        }}

        .lightbox-close {{
            position: absolute;
            top: 20px;
            right: 24px;
            font-size: 2rem;
            color: #fff;
            cursor: pointer;
            width: 48px;
            height: 48px;
            display: flex;
            align-items: center;
            justify-content: center;
            border-radius: 50%;
            background: rgba(255,255,255,0.1);
            border: none;
            -webkit-tap-highlight-color: transparent;
        }}

        .lightbox-close:active {{
            background: rgba(255,255,255,0.2);
        }}

        /* ===== Scroll to Top ===== */
        .scroll-top {{
            position: fixed;
            bottom: 30px;
            right: 24px;
            width: 52px;
            height: 52px;
            border-radius: 50%;
            background: linear-gradient(135deg, #f093fb, #f5576c);
            color: #fff;
            border: none;
            font-size: 1.4rem;
            cursor: pointer;
            box-shadow: 0 6px 20px rgba(245, 87, 108, 0.4);
            display: none;
            align-items: center;
            justify-content: center;
            z-index: 99;
            transition: transform 0.2s ease;
        }}

        .scroll-top.visible {{
            display: flex;
        }}

        .scroll-top:active {{
            transform: scale(0.9);
        }}

        /* ===== No Results ===== */
        .no-results {{
            text-align: center;
            padding: 60px 20px;
            color: rgba(255,255,255,0.3);
            font-size: 1.1rem;
            display: none;
        }}

        /* ===== Responsive ===== */
        @media (max-width: 768px) {{
            .header {{
                padding: 16px 14px 12px;
            }}
            .header h1 {{
                font-size: 1.2rem;
            }}
            .subtitle {{
                font-size: 0.8rem;
                margin-top: 4px;
            }}
            .search-bar {{
                margin-top: 12px;
            }}
            .search-bar input {{
                padding: 12px 14px;
                font-size: 0.9rem;
                border-radius: 12px;
            }}
            .container {{
                padding: 12px 10px 80px;
            }}
            .design-card {{
                border-radius: 16px;
                margin-bottom: 12px;
            }}
            .design-header {{
                padding: 14px 14px;
                flex-wrap: wrap;
                gap: 8px;
            }}
            .design-header h2 {{
                font-size: 1.15rem;
            }}
            .customize-btn {{
                font-size: 0.72rem;
                padding: 5px 12px;
                order: 3;
            }}
            .part-count {{
                font-size: 0.7rem;
                padding: 3px 10px;
            }}
            .chevron {{
                font-size: 0.7rem;
            }}
            .design-parts {{
                grid-template-columns: repeat(auto-fill, minmax(min(140px, 45%), 1fr));
                gap: 10px;
                padding: 0 12px 12px;
            }}
            .part-card {{
                border-radius: 12px;
            }}
            .part-card img {{
                border-radius: 12px 12px 0 0;
            }}
            .part-label {{
                padding: 8px 10px;
                font-size: 0.78rem;
            }}
            .lightbox img {{
                max-width: 95vw;
                max-height: 70vh;
            }}
            .lightbox-title {{
                font-size: 1rem;
            }}
            .scroll-top {{
                width: 44px;
                height: 44px;
                bottom: 20px;
                right: 16px;
                font-size: 1.2rem;
            }}
            .no-results {{
                font-size: 0.95rem;
                padding: 40px 16px;
            }}
        }}

        @media (max-width: 400px) {{
            .header h1 {{
                font-size: 1.05rem;
            }}
            .design-header h2 {{
                font-size: 1.05rem;
            }}
            .design-parts {{
                grid-template-columns: repeat(2, 1fr);
                gap: 8px;
                padding: 0 10px 10px;
            }}
        }}

        @media (min-width: 1024px) {{
            .design-parts {{
                grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
            }}
        }}
    </style>
</head>
<body>

    <div class="header">
        <h1>✨ Padmasree & Thread</h1>
        <p class="subtitle">Embroidery Design Portfolio</p>
        <div class="search-bar">
            <span class="search-icon">🔍</span>
            <input type="text" id="searchInput" placeholder="Search by design number (e.g. H29)..." autocomplete="off" autocorrect="off" spellcheck="false">
        </div>
        <p class="result-count" id="resultCount">{len(sorted_designs)} designs</p>
    </div>

    <div class="container" id="designsContainer">
        {cards_html}
        <div class="no-results" id="noResults">No designs found. Try a different search.</div>
    </div>

    <!-- Lightbox -->
    <div class="lightbox" id="lightbox" onclick="closeLightbox()">
        <button class="lightbox-close" onclick="closeLightbox()" aria-label="Close">✕</button>
        <img id="lightboxImg" src="" alt="">
        <div class="lightbox-title" id="lightboxTitle"></div>
    </div>

    <!-- Scroll to top -->
    <button class="scroll-top" id="scrollTopBtn" onclick="window.scrollTo({{top:0,behavior:'smooth'}})">↑</button>

    <script>
        // Toggle design card open/close
        function toggleDesign(header) {{
            const card = header.closest('.design-card');
            card.classList.toggle('expanded');
        }}

        // Lightbox
        function openLightbox(src, title) {{
            event.stopPropagation();
            document.getElementById('lightboxImg').src = src;
            document.getElementById('lightboxTitle').textContent = title;
            document.getElementById('lightbox').classList.add('active');
            document.body.style.overflow = 'hidden';
        }}

        function closeLightbox() {{
            document.getElementById('lightbox').classList.remove('active');
            document.body.style.overflow = '';
        }}

        // Search
        const searchInput = document.getElementById('searchInput');
        const designs = document.querySelectorAll('.design-card');
        const resultCount = document.getElementById('resultCount');
        const noResults = document.getElementById('noResults');

        searchInput.addEventListener('input', function() {{
            const query = this.value.toLowerCase().trim();
            let visible = 0;

            designs.forEach(card => {{
                const id = card.getAttribute('data-design');
                if (!query || id.includes(query)) {{
                    card.classList.remove('hidden');
                    visible++;
                }} else {{
                    card.classList.add('hidden');
                }}
            }});

            resultCount.textContent = visible + ' design' + (visible !== 1 ? 's' : '');
            noResults.style.display = visible === 0 ? 'block' : 'none';
        }});

        // Scroll to top button
        window.addEventListener('scroll', function() {{
            document.getElementById('scrollTopBtn').classList.toggle('visible', window.scrollY > 400);
        }});

        // Keyboard: Escape closes lightbox
        document.addEventListener('keydown', function(e) {{
            if (e.key === 'Escape') closeLightbox();
        }});
    </script>
</body>
</html>'''

    html_path = Path(__file__).parent / "portfolio.html"
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"\n[OK] Portfolio HTML saved to: {html_path}")


def main():
    if not BASE_DIR.exists():
        print(f"ERROR: Design folder not found at {BASE_DIR}")
        sys.exit(1)

    print(f"Source: {BASE_DIR}")
    print(f"Output: {OUTPUT_DIR}")
    print()

    # Collect all DST files grouped by design folder
    designs = {}
    dst_files = []

    for root, dirs, files in os.walk(BASE_DIR):
        for f in files:
            if f.upper().endswith('.DST'):
                dst_path = Path(root) / f
                design_id = Path(root).name  # e.g., "H1", "H29"
                part_name = Path(f).stem       # e.g., "back", "front", "hand"

                if design_id not in designs:
                    designs[design_id] = []

                png_filename = part_name + '.png'
                designs[design_id].append({
                    'name': part_name,
                    'filename': png_filename,
                    'dst_path': dst_path,
                })
                dst_files.append((dst_path, OUTPUT_DIR / design_id / png_filename, design_id, part_name))

    total = len(dst_files)
    print(f"Found {total} DST files in {len(designs)} designs\n")

    # Convert all files
    success = 0
    errors = 0
    for i, (dst_path, png_path, design_id, part_name) in enumerate(dst_files, 1):
        pct = int(i / total * 100)
        print(f"  [{pct:3d}%] Converting {design_id}/{part_name}.DST ...", end=" ")
        if convert_dst_to_png(dst_path, png_path):
            print("OK")
            success += 1
        else:
            print("FAIL")
            errors += 1

    print(f"\n{'='*50}")
    print(f"Converted: {success}/{total}")
    if errors:
        print(f"Errors: {errors}")

    # Generate HTML portfolio
    print("\nGenerating portfolio page...")
    generate_portfolio_html(OUTPUT_DIR, designs)

    print(f"\nDone! Open portfolio.html in your browser to view the designs.")


if __name__ == '__main__':
    main()
