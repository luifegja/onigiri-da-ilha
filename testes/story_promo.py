"""Story 1080x1920 de promoção com foto real, título, sabores e selo de preço.

Uso: python testes/story_promo.py <foto> <saida.jpg> "<sabores>" "<preço>" ["<chamada>"]
Ex.: python testes/story_promo.py public/assets/fotos/salmao-hibisco-1200.webp saida.jpg "Salmão e atum" "12,90" "Só hoje!"
"""
import sys
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent.parent
FOTO, SAIDA = Path(sys.argv[1]), Path(sys.argv[2])
SABORES, PRECO = sys.argv[3], sys.argv[4]
CHAMADA = sys.argv[5] if len(sys.argv) > 5 else 'Só hoje!'
W, H = 1080, 1920
PH = 1200  # altura do bloco da foto

im = Image.open(FOTO).convert('RGB')
im = ImageEnhance.Contrast(im).enhance(1.06)
im = ImageEnhance.Color(im).enhance(1.08)
im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=2))
alt = round(im.height * W / im.width)
im = im.resize((W, alt), Image.LANCZOS)
tratada = SAIDA.with_name(SAIDA.stem + '-foto.jpg')
im.save(tratada, quality=95)

reais, cent = (PRECO.split(',') + ['00'])[:2]
logo = (RAIZ / 'public/assets/logo/logo-512.png').as_uri()
html = f'''<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Kaushan+Script&family=Barlow+Condensed:wght@700;800&family=Nunito+Sans:wght@800;900&display=swap">
<style>*{{margin:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;position:relative;overflow:hidden;background:#0E3B43}}
.f{{position:absolute;left:0;top:0;width:{W}px;height:{PH}px;background:url({tratada.as_uri()}) center 35%/cover}}
.f::after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,59,67,.55) 0%,rgba(14,59,67,0) 22%,rgba(14,59,67,0) 55%,#0E3B43 92%)}}
.top{{position:absolute;top:150px;left:0;right:0;display:flex;justify-content:center}}
.tag{{background:#E8434A;color:#FBF7EE;font:900 44px/1 "Nunito Sans",sans-serif;letter-spacing:.08em;text-transform:uppercase;padding:20px 40px;border-radius:999px;box-shadow:0 10px 30px rgba(0,0,0,.25)}}
.tx{{position:absolute;left:80px;right:80px;top:{PH - 430}px}}
.l1{{font:800 200px/.85 "Barlow Condensed",sans-serif;text-transform:uppercase;color:#FBF7EE;letter-spacing:-.01em}}
.l2{{font:400 130px/1 "Kaushan Script",cursive;color:#7FD3D0;margin:4px 0 0 6px;transform:rotate(-4deg);transform-origin:left}}
.selo{{position:absolute;right:70px;top:{PH - 60}px;width:400px;height:400px;border-radius:50%;background:#F5B21B;transform:rotate(-8deg);display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:0 18px 40px rgba(0,0,0,.35);color:#0E3B43}}
.selo small{{font:800 40px/1 "Nunito Sans",sans-serif;text-transform:uppercase;letter-spacing:.04em}}
.selo .p{{display:flex;align-items:flex-start;font:800 170px/.9 "Barlow Condensed",sans-serif;margin-top:6px}}
.selo .p i{{font-style:normal;font-size:56px;margin:18px 6px 0 0}}
.selo .p b{{font-size:80px;margin-top:12px}}
.ch{{position:absolute;left:80px;top:{PH + 90}px;max-width:520px;font:900 64px/1 "Nunito Sans",sans-serif;color:#F5B21B;text-transform:uppercase}}
.ch span{{display:block;font:800 38px/1.3 "Nunito Sans",sans-serif;color:#FBF7EE;text-transform:none;margin-top:14px}}
.mc{{position:absolute;left:0;right:0;bottom:210px;display:flex;justify-content:center;align-items:center;gap:22px;font:800 40px/1 "Nunito Sans",sans-serif;color:#FBF7EE}}
.mc img{{width:96px;height:96px;border-radius:50%;background:#fff;box-shadow:0 0 0 5px #7FD3D0}}
</style></head><body>
<div class="f"></div>
<div class="top"><div class="tag">Promoção de hoje</div></div>
<div class="tx"><div class="l1">Onigiri</div><div class="l2">{SABORES}</div></div>
<div class="selo"><small>por apenas</small><div class="p"><i>R$</i>{reais}<b>,{cent}</b></div></div>
<div class="ch">{CHAMADA}<span>Peça pelo WhatsApp ou pelo link 🍙</span></div>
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
