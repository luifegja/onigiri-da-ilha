"""Reel de tipografia cinética "Puxa. Puxa. Crec." (1080x1920, 30 fps), sem IA: HTML + CSS animado,
capturado quadro a quadro pelo Playwright (as animações são pausadas e posicionadas no tempo exato) e codificado no ffmpeg.
Uso: python testes/reel_tipografia.py → public/conteudo/video/reel-puxa-crec.mp4
"""
import shutil, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent.parent
TMP = RAIZ / 'testes/.reels/tipo'; shutil.rmtree(TMP, ignore_errors=True); TMP.mkdir(parents=True)
OUT = RAIZ / 'public/conteudo/video'
A = RAIZ / 'public/assets'
FPS, DUR = 30, 8.0

HTML = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="{(A / 'ds.css').as_uri()}">
<style>*{{margin:0;box-sizing:border-box}}
.q{{position:relative;width:1080px;height:1920px;overflow:hidden;background:var(--sol)}}
.q::after{{content:"";position:absolute;inset:0;background:var(--grao);mix-blend-mode:multiply;opacity:.16}}
.bloco{{position:absolute;inset:0;opacity:0}}
.n{{position:absolute;left:60px;top:170px;font:800 420px/.8 var(--f-marca)}}
.t{{position:absolute;left:70px;top:560px;font:800 190px/.86 var(--f-marca);text-transform:uppercase;color:var(--nori)}}
.papel{{position:absolute;background:#fff;padding:18px 18px 18px;box-shadow:0 30px 60px rgba(0,0,0,.28)}}
.papel img{{display:block;width:100%;height:100%;object-fit:cover}}
.mao{{position:absolute;font:400 64px/1 var(--f-mao);color:var(--abismo)}}
@keyframes entra{{0%{{opacity:0;transform:translateY(80px) rotate(-4deg)}}12%{{opacity:1;transform:none}}88%{{opacity:1}}100%{{opacity:0}}}}
@keyframes bate{{0%{{transform:scale(1.6);opacity:0}}10%{{transform:scale(.94);opacity:1}}16%{{transform:scale(1)}}100%{{transform:scale(1)}}}}
@keyframes foto{{0%{{transform:translateY(500px) rotate(10deg)}}14%{{transform:translateY(0) rotate(var(--g))}}100%{{transform:translateY(-30px) rotate(var(--g))}}}}
@keyframes fundo{{0%,24%{{background:var(--sol)}}25%,49%{{background:var(--mar)}}50%,74%{{background:var(--abismo)}}75%,100%{{background:var(--hibisco)}}}}
.q{{animation:fundo {DUR}s steps(1,end) both}}
#b1{{animation:entra 2s 0s both}} #b2{{animation:entra 2s 2s both}} #b3{{animation:entra 2s 4s both}} #b4{{animation:entra 2.2s 6s both}}
#b1 .t{{animation:bate 2s 0s both}}#b2 .t{{animation:bate 2s 2s both}}#b3 .t{{animation:bate 2s 4s both}}#b4 .t{{animation:bate 2s 6s both}}
#b1 .papel{{animation:foto 2s 0s both}}#b2 .papel{{animation:foto 2s 2s both}}#b3 .papel{{animation:foto 2s 4s both}}
</style></head><body><div class="q">
<div class="bloco" id="b1"><b class="n" style="color:var(--hibisco)">1</b><h2 class="t">Puxa a<br>fitinha.</h2>
  <figure class="papel" style="--g:-4deg;left:260px;top:1000px;width:620px;height:760px"><img src="{(A / 'fotos/retrato-embalagem-1200.webp').as_uri()}"></figure></div>
<div class="bloco" id="b2"><b class="n" style="color:var(--sol)">2</b><h2 class="t" style="color:#fff">Puxa os<br>lados.</h2>
  <figure class="papel" style="--g:3deg;left:200px;top:1000px;width:660px;height:760px"><img src="{(A / 'fotos/embalagem-sol-1200.webp').as_uri()}"></figure></div>
<div class="bloco" id="b3"><b class="n" style="color:var(--sol)">3</b><h2 class="t" style="color:var(--arroz)">Morde.<br><span style="color:var(--sol)">Crec.</span></h2>
  <figure class="papel" style="--g:-2deg;left:110px;top:1060px;width:860px;height:680px"><img src="{(A / 'fotos/nori-areia-1200.webp').as_uri()}"></figure></div>
<div class="bloco" id="b4"><h2 class="t" style="top:420px;color:#fff;font-size:200px">Agora<br>você<br><span style="color:var(--sol-claro)">sabe.</span></h2>
  <p class="mao" style="left:80px;top:1220px;color:#fff;transform:rotate(-4deg)">peça o seu: link na bio</p>
  <p style="position:absolute;left:80px;bottom:120px;font:800 40px/1 var(--f-marca);letter-spacing:.06em;color:#fff">@onigiridailhagja</p></div>
</div></body></html>'''

pag = TMP / 'tipo.html'; pag.write_text(HTML, encoding='utf-8')
with sync_playwright() as p:
    nav = p.chromium.launch(); pg = nav.new_page(viewport={'width': 1080, 'height': 1920})
    pg.goto(pag.as_uri(), wait_until='networkidle'); pg.evaluate('document.fonts.ready')
    pg.evaluate('document.getAnimations().forEach(a => a.pause())')
    for k in range(int(FPS * DUR)):
        ms = k * 1000 / FPS
        pg.evaluate(f'document.getAnimations().forEach(a => a.currentTime = {ms})')
        pg.screenshot(path=str(TMP / f'f{k:04d}.jpg'), type='jpeg', quality=92)
    nav.close()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', str(TMP / 'f%04d.jpg'), '-c:v', 'libx264', '-crf', '20',
                '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(OUT / 'reel-puxa-crec.mp4')], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(OUT / 'reel-puxa-crec.mp4'), '-ss', '4.6', '-frames:v', '1', '-vf', 'scale=540:-2', '-q:v', '4',
                str(OUT / 'reel-puxa-crec.jpg')], check=True)
print('ok')
