"""Renderiza o folder 10x15 (com 3 mm de sangria) em PDF e PNG 300 dpi.
Uso: python testes/folder/render_folder.py  -> public/conteudo/baixar/folder-10x15.{pdf,jpg}"""
from pathlib import Path
from playwright.sync_api import sync_playwright
RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / 'testes/folder/folder-10x15.html'
OUT = RAIZ / 'public/conteudo/baixar'
MM = 96 / 25.4
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': round(106 * MM), 'height': round(156 * MM)}, device_scale_factor=300 / 96)
    pg.goto(SRC.as_uri(), wait_until='networkidle')
    pg.wait_for_function('document.fonts.status==="loaded" && document.querySelector("#qr img[src], #qr canvas")')
    pg.wait_for_timeout(400)
    from io import BytesIO
    from PIL import Image
    png = pg.screenshot(clip={'x': 0, 'y': 0, 'width': 106 * MM, 'height': 156 * MM})
    Image.open(BytesIO(png)).convert('RGB').save(OUT / 'folder-10x15.jpg', quality=95, dpi=(300, 300))
    pg.pdf(path=str(OUT / 'folder-10x15.pdf'), width='106mm', height='156mm', print_background=True)
    b.close()
print('ok')
