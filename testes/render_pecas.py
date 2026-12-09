"""Renderiza cada <section class="peca"> de public/conteudo/pecas.html em PNG/JPG.

Uso: python testes/render_pecas.py [ids...]
Saída: public/conteudo/img/<id>.jpg (1080x1350 ou 1080x1920) e miniaturas <id>-m.jpg.
"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
PAG = (RAIZ / 'public/conteudo/pecas.html').as_uri()
SAIDA = RAIZ / 'public/conteudo/img'
SAIDA.mkdir(parents=True, exist_ok=True)

with sync_playwright() as p:
    nav = p.chromium.launch()
    pg = nav.new_page(viewport={'width': 1200, 'height': 2000})
    pg.goto(PAG, wait_until='networkidle')
    pg.evaluate('document.fonts.ready')
    ids = sys.argv[1:] or pg.eval_on_selector_all('.peca', 'els => els.map(e => e.id)')
    for i in ids:
        png = SAIDA / f'{i}.png'
        pg.locator(f'#{i}').screenshot(path=str(png))
        im = Image.open(png).convert('RGB')
        im.save(SAIDA / f'{i}.jpg', quality=88)
        im.resize((360, im.height * 360 // im.width), Image.LANCZOS).save(SAIDA / f'{i}-m.jpg', quality=80)
        png.unlink()
        print(i, im.size)
    nav.close()
