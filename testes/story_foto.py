"""Story 1080x1920 a partir de uma foto real do Patrick: trata a foto (cor, contraste, nitidez)
e coloca uma frase na tipografia da marca, com logo e @.

Uso: python testes/story_foto.py <foto> <saida.jpg> "<linha 1>" "<linha 2 em pincel>" ["<apoio>"]
"""
import sys
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent.parent
FOTO, SAIDA = Path(sys.argv[1]), Path(sys.argv[2])
L1, L2 = sys.argv[3], sys.argv[4]
APOIO = sys.argv[5] if len(sys.argv) > 5 else ''
W, H = 1080, 1920

# 1. trata a foto: um pouco mais quente, contraste, cor e nitidez
im = Image.open(FOTO).convert('RGB')
r, g, b = im.split()
r = r.point(lambda v: min(255, int(v * 1.04 + 2)))
b = b.point(lambda v: int(v * 0.95))
im = Image.merge('RGB', (r, g, b))
im = ImageEnhance.Contrast(im).enhance(1.10)
im = ImageEnhance.Color(im).enhance(1.15)
im = ImageEnhance.Brightness(im).enhance(1.03)
im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
alt = round(im.height * W / im.width)
im = im.resize((W, alt), Image.LANCZOS)
tratada = SAIDA.with_name(SAIDA.stem + '-foto.jpg')
im.save(tratada, quality=95)

logo = (RAIZ / 'public/assets/logo/logo-512.png').as_uri()
html = f'''<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Kaushan+Script&family=Barlow+Condensed:wght@800&family=Nunito+Sans:wght@700;800&display=swap">
<style>*{{margin:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;position:relative;overflow:hidden;background:#FBF7EE}}
.f{{position:absolute;left:0;top:0;width:{W}px;height:{alt}px;background:url({tratada.as_uri()}) center/cover}}
.f::after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(251,247,238,0) 62%,#FBF7EE 100%)}}
.tx{{position:absolute;left:80px;right:80px;top:{alt - 330}px}}
.l1{{font:800 190px/.86 "Barlow Condensed",sans-serif;text-transform:uppercase;color:#0E3B43;letter-spacing:-.01em}}
.l2{{font:400 150px/1 "Kaushan Script",cursive;color:#E8434A;margin:-10px 0 0 8px;transform:rotate(-4deg);transform-origin:left}}
.ap{{font:800 40px/1.25 "Nunito Sans",sans-serif;color:#0E3B43;margin-top:26px;max-width:860px}}
.mc{{position:absolute;left:80px;bottom:300px;display:flex;align-items:center;gap:22px;font:800 40px/1 "Nunito Sans",sans-serif;color:#0E3B43}}
.mc img{{width:96px;height:96px;border-radius:50%;background:#fff;box-shadow:0 0 0 5px #7FD3D0}}
</style></head><body>
<div class="f"></div>
<div class="tx"><div class="l1">{L1}</div><div class="l2">{L2}</div>{f'<div class="ap">{APOIO}</div>' if APOIO else ''}</div>
<div class="mc"><img src="{logo}" alt="">@onigiridailhagja</div>
</body></html>'''
pag = SAIDA.with_suffix('.html')
pag.write_text(html, encoding='utf-8')
with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={'width': W, 'height': H})
    pg.goto(pag.as_uri(), wait_until='networkidle')
    pg.evaluate('document.fonts.ready')
    pg.wait_for_timeout(200)
    png = SAIDA.with_suffix('.png')
    pg.screenshot(path=str(png))
    br.close()
Image.open(png).convert('RGB').save(SAIDA, quality=94)
png.unlink()
pag.unlink()
tratada.unlink()
print(SAIDA)
