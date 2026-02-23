"""
Generate the boutique homepage for 'Padmasree & Thread' embroidery boutique.
E-commerce style: product cards with back images as previews.
"""

import os
import json

BOUTIQUE_NAME = "Padmasree & Thread"
TAGLINE = "Handcrafted Embroidery — Designed with Love"

IMG_DIR = "portfolio_images"
OUTPUT = "portfolio.html"

def natural_sort_key(s):
    import re
    return [int(c) if c.isdigit() else c.lower() for c in re.split(r'(\d+)', s)]

def get_designs():
    designs = []
    for d in sorted(os.listdir(IMG_DIR), key=natural_sort_key):
        dpath = os.path.join(IMG_DIR, d)
        if not os.path.isdir(dpath):
            continue
        parts = sorted([f for f in os.listdir(dpath) if f.endswith('.png')], key=natural_sort_key)
        preview = next((f for f in parts if 'back' in f.lower()), parts[0])
        designs.append({
            'id': d,
            'parts': parts,
            'preview': preview,
            'count': len(parts)
        })
    return designs

def generate_html(designs):
    # Build product cards
    cards_html = ""
    for d in designs:
        parts_html = ""
        for p in d['parts']:
            pname = os.path.splitext(p)[0]
            parts_html += f'''
                    <div class="detail-part" onclick="openLightbox('portfolio_images/{d['id']}/{p}', '{d['id']} — {pname}')">
                        <img src="portfolio_images/{d['id']}/{p}" alt="{d['id']} - {pname}" loading="lazy">
                        <span class="detail-part-name">{pname}</span>
                    </div>'''

        cards_html += f'''
        <div class="product-card" data-design="{d['id'].lower()}" id="card-{d['id']}">
            <div class="product-image" onclick="toggleDetail('{d['id']}')">
                <img src="portfolio_images/{d['id']}/{d['preview']}" alt="{d['id']}" loading="lazy">
                <div class="product-overlay">
                    <span class="view-label">Tap to view all parts</span>
                </div>
            </div>
            <div class="product-info">
                <h3 class="product-name">{d['id']}</h3>
                <span class="product-parts">{d['count']} part{'s' if d['count'] != 1 else ''}</span>
                <a class="customize-link" href="designer.html?design={d['id']}&palette=royal_gold" onclick="event.stopPropagation()">
                    Customize Colors
                </a>
            </div>
            <div class="detail-view" id="detail-{d['id']}">
                <div class="detail-header">
                    <h4>All Parts — {d['id']}</h4>
                    <button class="detail-close" onclick="toggleDetail('{d['id']}')">&times;</button>
                </div>
                <div class="detail-grid">{parts_html}
                </div>
            </div>
        </div>'''

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=yes">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <title>{BOUTIQUE_NAME} — Embroidery Designs</title>
    <meta name="description" content="{BOUTIQUE_NAME} — Premium handcrafted embroidery designs. Browse 100 unique designs and customize colors.">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;500;600;700&family=Inter:wght@300;400;500;600&display=swap" rel="stylesheet">
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            -webkit-tap-highlight-color: transparent;
        }}

        body {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background: #0a0a0a;
            min-height: 100vh;
            color: #e0e0e0;
        }}

        /* ===== Header / Nav ===== */
        .nav {{
            background: rgba(10, 10, 10, 0.85);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border-bottom: 1px solid rgba(212, 175, 55, 0.15);
            padding: 16px 24px;
            position: sticky;
            top: 0;
            z-index: 100;
            display: flex;
            align-items: center;
            justify-content: center;
        }}

        .nav-brand {{
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 12px;
        }}

        .nav-logo {{
            height: 56px;
            display: block;
        }}

        .nav-brand .tagline {{
            font-size: 0.78rem;
            color: rgba(212, 175, 55, 0.7);
            text-transform: uppercase;
            letter-spacing: 3px;
            font-weight: 400;
        }}

        /* ===== Hero ===== */
        .hero {{
            text-align: center;
            padding: 48px 24px 32px;
            background: linear-gradient(180deg, rgba(212, 175, 55, 0.06) 0%, transparent 100%);
        }}

        .hero h2 {{
            font-family: 'Playfair Display', Georgia, serif;
            font-size: 2rem;
            font-weight: 400;
            color: #fff;
            margin-bottom: 8px;
        }}

        .hero p {{
            font-size: 0.95rem;
            color: rgba(255,255,255,0.5);
            font-weight: 300;
        }}

        .hero .collection-count {{
            display: inline-block;
            margin-top: 16px;
            padding: 6px 20px;
            border: 1px solid rgba(212, 175, 55, 0.3);
            border-radius: 30px;
            font-size: 0.75rem;
            color: #d4af37;
            letter-spacing: 2px;
            text-transform: uppercase;
        }}

        /* ===== Search ===== */
        .search-section {{
            max-width: 480px;
            margin: 0 auto 32px;
            padding: 0 20px;
        }}

        .search-bar {{
            position: relative;
        }}

        .search-bar input {{
            width: 100%;
            padding: 14px 20px 14px 48px;
            border-radius: 12px;
            border: 1px solid rgba(212, 175, 55, 0.2);
            background: rgba(255,255,255,0.04);
            color: #fff;
            font-size: 0.9rem;
            font-family: inherit;
            outline: none;
            transition: all 0.3s ease;
        }}

        .search-bar input::placeholder {{
            color: rgba(255,255,255,0.3);
        }}

        .search-bar input:focus {{
            border-color: rgba(212, 175, 55, 0.5);
            background: rgba(255,255,255,0.06);
            box-shadow: 0 0 20px rgba(212, 175, 55, 0.1);
        }}

        .search-icon {{
            position: absolute;
            left: 16px;
            top: 50%;
            transform: translateY(-50%);
            font-size: 1.1rem;
            opacity: 0.4;
        }}

        .result-count {{
            text-align: center;
            margin-top: 10px;
            font-size: 0.75rem;
            color: rgba(255,255,255,0.35);
        }}

        /* ===== Product Grid ===== */
        .product-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
            gap: 20px;
            max-width: 1300px;
            margin: 0 auto;
            padding: 0 20px 100px;
        }}

        /* ===== Product Card ===== */
        .product-card {{
            background: rgba(255,255,255,0.03);
            border-radius: 16px;
            overflow: hidden;
            border: 1px solid rgba(255,255,255,0.06);
            transition: all 0.3s ease;
            position: relative;
        }}

        .product-card:hover {{
            border-color: rgba(212, 175, 55, 0.2);
            box-shadow: 0 8px 30px rgba(0,0,0,0.3);
            transform: translateY(-2px);
        }}

        .product-card.hidden {{
            display: none;
        }}

        .product-image {{
            position: relative;
            cursor: pointer;
            overflow: hidden;
        }}

        .product-image img {{
            width: 100%;
            aspect-ratio: 1;
            object-fit: contain;
            background: #1a1a1a;
            display: block;
            transition: transform 0.4s ease;
        }}

        .product-card:hover .product-image img {{
            transform: scale(1.03);
        }}

        .product-overlay {{
            position: absolute;
            bottom: 0;
            left: 0;
            right: 0;
            padding: 24px 12px 10px;
            background: linear-gradient(transparent, rgba(0,0,0,0.7));
            opacity: 0;
            transition: opacity 0.3s ease;
        }}

        .product-card:hover .product-overlay {{
            opacity: 1;
        }}

        .view-label {{
            font-size: 0.72rem;
            color: rgba(255,255,255,0.8);
            text-transform: uppercase;
            letter-spacing: 1px;
        }}

        .product-info {{
            padding: 14px 16px;
            display: flex;
            align-items: center;
            gap: 10px;
        }}

        .product-name {{
            font-family: 'Playfair Display', Georgia, serif;
            font-size: 1.05rem;
            font-weight: 600;
            color: #fff;
            flex: 1;
        }}

        .product-parts {{
            font-size: 0.7rem;
            color: rgba(255,255,255,0.4);
            background: rgba(255,255,255,0.06);
            padding: 3px 10px;
            border-radius: 20px;
            white-space: nowrap;
        }}

        .customize-link {{
            font-size: 0.7rem;
            font-weight: 600;
            color: #d4af37;
            text-decoration: none;
            padding: 5px 12px;
            border: 1px solid rgba(212, 175, 55, 0.3);
            border-radius: 20px;
            white-space: nowrap;
            transition: all 0.2s ease;
        }}

        .customize-link:hover {{
            background: rgba(212, 175, 55, 0.15);
        }}

        .customize-link:active {{
            transform: scale(0.95);
        }}

        /* ===== Detail View (All Parts) ===== */
        .detail-view {{
            display: none;
            border-top: 1px solid rgba(212, 175, 55, 0.1);
            padding: 16px;
            background: rgba(0,0,0,0.2);
        }}

        .detail-view.open {{
            display: block;
        }}

        .detail-header {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 12px;
        }}

        .detail-header h4 {{
            font-family: 'Playfair Display', Georgia, serif;
            font-size: 0.9rem;
            color: #d4af37;
            font-weight: 500;
        }}

        .detail-close {{
            background: rgba(255,255,255,0.1);
            border: none;
            color: #fff;
            width: 32px;
            height: 32px;
            border-radius: 50%;
            font-size: 1.2rem;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
        }}

        .detail-close:active {{
            background: rgba(255,255,255,0.2);
        }}

        .detail-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
            gap: 10px;
        }}

        .detail-part {{
            text-align: center;
            cursor: pointer;
        }}

        .detail-part img {{
            width: 100%;
            aspect-ratio: 1;
            object-fit: contain;
            background: #1a1a1a;
            border-radius: 10px;
            display: block;
            transition: transform 0.2s ease;
        }}

        .detail-part:active img {{
            transform: scale(0.95);
        }}

        .detail-part-name {{
            display: block;
            font-size: 0.68rem;
            color: rgba(255,255,255,0.5);
            margin-top: 6px;
            text-transform: capitalize;
        }}

        /* ===== Lightbox ===== */
        .lightbox {{
            display: none;
            position: fixed;
            inset: 0;
            z-index: 1000;
            background: rgba(0,0,0,0.95);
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
            background: #1a1a1a;
        }}

        .lightbox-title {{
            color: #d4af37;
            font-family: 'Playfair Display', Georgia, serif;
            font-size: 1.1rem;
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
            width: 48px;
            height: 48px;
            border-radius: 50%;
            background: linear-gradient(135deg, #d4af37, #b8941f);
            color: #0a0a0a;
            border: none;
            font-size: 1.3rem;
            cursor: pointer;
            box-shadow: 0 6px 20px rgba(212, 175, 55, 0.3);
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
            font-size: 1rem;
            display: none;
            grid-column: 1 / -1;
        }}

        /* ===== Footer ===== */
        .footer {{
            text-align: center;
            padding: 40px 20px;
            border-top: 1px solid rgba(212, 175, 55, 0.1);
            margin-top: 40px;
        }}

        .footer-brand {{
            font-family: 'Playfair Display', Georgia, serif;
            font-size: 1.1rem;
            color: #d4af37;
            margin-bottom: 6px;
        }}

        .footer-text {{
            font-size: 0.72rem;
            color: rgba(255,255,255,0.3);
            letter-spacing: 1px;
        }}

        /* ===== Responsive — Tablet ===== */
        @media (max-width: 768px) {{
            .nav {{
                padding: 14px 16px;
            }}
            .nav-logo {{
                height: 32px;
            }}
            .nav-brand .tagline {{
                font-size: 0.65rem;
                letter-spacing: 2px;
            }}
            .hero {{
                padding: 32px 20px 24px;
            }}
            .hero h2 {{
                font-size: 1.4rem;
            }}
            .hero p {{
                font-size: 0.85rem;
            }}
            .hero .collection-count {{
                font-size: 0.68rem;
                padding: 5px 16px;
            }}
            .product-grid {{
                grid-template-columns: repeat(auto-fill, minmax(min(170px, 45%), 1fr));
                gap: 12px;
                padding: 0 12px 80px;
            }}
            .product-card {{
                border-radius: 14px;
            }}
            .product-info {{
                padding: 10px 12px;
                flex-wrap: wrap;
                gap: 6px;
            }}
            .product-name {{
                font-size: 0.95rem;
                min-width: 40px;
            }}
            .product-parts {{
                font-size: 0.65rem;
                padding: 2px 8px;
            }}
            .customize-link {{
                font-size: 0.65rem;
                padding: 4px 10px;
            }}
            .product-overlay {{
                opacity: 1;
                padding: 16px 10px 8px;
            }}
            .view-label {{
                font-size: 0.65rem;
            }}
            .detail-grid {{
                grid-template-columns: repeat(auto-fill, minmax(80px, 1fr));
                gap: 8px;
            }}
            .detail-part-name {{
                font-size: 0.62rem;
            }}
            .lightbox img {{
                max-width: 95vw;
                max-height: 70vh;
                border-radius: 8px;
            }}
            .lightbox-close {{
                top: 14px;
                right: 14px;
                width: 42px;
                height: 42px;
                font-size: 1.6rem;
            }}
            .scroll-top {{
                width: 42px;
                height: 42px;
                bottom: 20px;
                right: 14px;
                font-size: 1.1rem;
            }}
            .search-section {{
                margin-bottom: 24px;
            }}
            .search-bar input {{
                padding: 12px 16px 12px 42px;
                font-size: 0.85rem;
                border-radius: 10px;
            }}
        }}

        /* ===== Responsive — Small Phone ===== */
        @media (max-width: 400px) {{
            .nav-logo {{
                height: 28px;
            }}
            .nav-brand .tagline {{
                font-size: 0.6rem;
                letter-spacing: 1.5px;
            }}
            .hero h2 {{
                font-size: 1.2rem;
            }}
            .product-grid {{
                grid-template-columns: repeat(2, 1fr);
                gap: 10px;
                padding: 0 10px 80px;
            }}
            .product-name {{
                font-size: 0.85rem;
            }}
            .customize-link {{
                font-size: 0.6rem;
                padding: 3px 8px;
            }}
        }}

        /* ===== Responsive — Desktop ===== */
        @media (min-width: 1024px) {{
            .product-grid {{
                grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
            }}
        }}
    </style>
</head>
<body>

    <nav class="nav">
        <div class="nav-brand">
            <img src="logo.svg" alt="{BOUTIQUE_NAME}" class="nav-logo">
        </div>
    </nav>

    <section class="hero">
        <h2>Our Collection</h2>
        <p>Explore {len(designs)} unique embroidery designs</p>
        <span class="collection-count">{len(designs)} Designs</span>
    </section>

    <div class="search-section">
        <div class="search-bar">
            <span class="search-icon">🔍</span>
            <input type="text" id="searchInput" placeholder="Search designs (e.g. H29)..." autocomplete="off" autocorrect="off" spellcheck="false">
        </div>
        <p class="result-count" id="resultCount">{len(designs)} designs</p>
    </div>

    <div class="product-grid" id="productGrid">
        {cards_html}
        <div class="no-results" id="noResults">No designs found</div>
    </div>

    <!-- Lightbox -->
    <div class="lightbox" id="lightbox" onclick="closeLightbox()">
        <button class="lightbox-close" onclick="closeLightbox()">&times;</button>
        <img id="lightboxImg" src="" alt="">
        <p class="lightbox-title" id="lightboxTitle"></p>
    </div>

    <!-- Scroll to Top -->
    <button class="scroll-top" id="scrollTop" onclick="window.scrollTo({{top:0,behavior:'smooth'}})">↑</button>

    <!-- Footer -->
    <footer class="footer">
        <p class="footer-brand">✿ {BOUTIQUE_NAME}</p>
        <p class="footer-text">Premium Handcrafted Embroidery Designs</p>
    </footer>

    <script>
        // ===== Search =====
        var searchInput = document.getElementById('searchInput');
        var resultCount = document.getElementById('resultCount');
        var noResults = document.getElementById('noResults');

        searchInput.addEventListener('input', function() {{
            var query = this.value.toLowerCase().trim();
            var cards = document.querySelectorAll('.product-card');
            var count = 0;

            cards.forEach(function(card) {{
                var design = card.getAttribute('data-design');
                var match = !query || design.indexOf(query) !== -1;
                card.classList.toggle('hidden', !match);
                if (match) count++;
            }});

            resultCount.textContent = count + ' design' + (count !== 1 ? 's' : '');
            noResults.style.display = count === 0 ? 'block' : 'none';
        }});

        // ===== Toggle Detail View =====
        function toggleDetail(designId) {{
            var detail = document.getElementById('detail-' + designId);
            var card = document.getElementById('card-' + designId);
            if (detail.classList.contains('open')) {{
                detail.classList.remove('open');
            }} else {{
                // Close all others first
                document.querySelectorAll('.detail-view.open').forEach(function(d) {{
                    d.classList.remove('open');
                }});
                detail.classList.add('open');
                // Scroll card into view
                setTimeout(function() {{
                    card.scrollIntoView({{ behavior: 'smooth', block: 'nearest' }});
                }}, 100);
            }}
        }}

        // ===== Lightbox =====
        function openLightbox(src, title) {{
            event.stopPropagation();
            var lb = document.getElementById('lightbox');
            document.getElementById('lightboxImg').src = src;
            document.getElementById('lightboxTitle').textContent = title;
            lb.classList.add('active');
            document.body.style.overflow = 'hidden';
        }}

        function closeLightbox() {{
            var lb = document.getElementById('lightbox');
            lb.classList.remove('active');
            document.body.style.overflow = '';
        }}

        // ===== Scroll to Top =====
        var scrollBtn = document.getElementById('scrollTop');
        window.addEventListener('scroll', function() {{
            scrollBtn.classList.toggle('visible', window.scrollY > 500);
        }});

        // ===== Keyboard =====
        document.addEventListener('keydown', function(e) {{
            if (e.key === 'Escape') closeLightbox();
        }});
    </script>
</body>
</html>'''

    return html

if __name__ == '__main__':
    designs = get_designs()
    print(f"Found {len(designs)} designs")
    html = generate_html(designs)
    with open(OUTPUT, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"[OK] Written to {OUTPUT} ({len(html):,} bytes)")
