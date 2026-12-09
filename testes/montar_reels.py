"""Monta os Reels (1080x1920) a partir dos clipes do Higgsfield (midia/higgsfield/v*.mp4).

Cada cena = fundo opaco (cor + papel branco) + clipe dentro do papel + camada da frente (fita, texto).
As camadas vêm de HTML renderizado pelo Playwright com as fontes e cores do ds.css.
Uso: python testes/montar_reels.py   → public/conteudo/video/*.mp4 e *.jpg (pôster)
"""
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent.parent
HF = RAIZ / 'midia/higgsfield'
TMP = RAIZ / 'testes/.reels'
OUT = RAIZ / 'public/conteudo/video'
TMP.mkdir(exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
CSS = (RAIZ / 'public/assets/ds.css').as_uri()
LOGO = (RAIZ / 'public/assets/logo/avatar.png').as_uri()

# janela do vídeo dentro do papel (3:4)
VX, VY, VW, VH = 120, 470, 840, 1136

CENAS = [
  # id, clipe, início, duração, cor de fundo, giro do papel, título (html), nota à mão, cor do título
  ('s1', 'v3-prato-sol-b.mp4', 0.2, 3.6, 'var(--abismo)', -1.5, 'Feito<br><span style="color:var(--sol)">hoje.</span>', 'salmão + gergelim', 'var(--arroz)'),
  ('s2', 'v2-hibisco.mp4', 0.3, 3.4, 'var(--hibisco)', 1.5, 'Almoço<br>na mão.', 'sem talher', '#fff'),
  ('s3', 'v1-embalagem-sol.mp4', 0.0, 2.8, 'var(--mar)', -1, 'Embalado<br><span style="color:var(--sol)">um a um.</span>', 'puxa a fitinha', '#fff'),
  ('s4', 'v4-nori.mp4', 0.4, 3.6, 'var(--areia)', 1.2, 'Alga à parte.<br><span style="color:var(--hibisco)">Crec.</span>', 'chega crocante', 'var(--nori)'),
]

def pagina(corpo):
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="{CSS}">
<style>*{{margin:0;box-sizing:border-box}}html,body{{background:transparent}}
.q{{position:relative;width:1080px;height:1920px;overflow:hidden}}
.g::after{{content:"";position:absolute;inset:0;background:var(--grao);mix-blend-mode:multiply;opacity:.16}}
.tt{{position:absolute;left:70px;top:120px;font:800 150px/.86 var(--f-marca);text-transform:uppercase}}
.mao{{position:absolute;font:400 58px/1 var(--f-mao)}}
.fita{{position:absolute;width:230px;height:60px;background:rgba(240,224,180,.86);
 clip-path:polygon(2% 8%,10% 0,20% 9%,32% 1%,45% 7%,58% 0,70% 8%,83% 1%,96% 6%,100% 92%,88% 100%,76% 93%,63% 100%,50% 92%,38% 100%,25% 93%,12% 100%,0 94%)}}
.arroba{{position:absolute;left:70px;bottom:90px;display:flex;gap:16px;align-items:center;font:800 34px/1 var(--f-marca);letter-spacing:.06em}}
.arroba img{{width:64px;height:64px;border-radius:50%}}
</style></head><body>{corpo}</body></html>'''

def abrir(pg, html):
    # arquivo em disco (e não set_content) para o Chromium poder ler o ds.css e o logo locais
    f = TMP / 'camada.html'; f.write_text(pagina(html), encoding='utf-8')
    pg.goto(f.as_uri(), wait_until='networkidle'); pg.evaluate('document.fonts.ready')

def camadas(pg, c):
    i, _, _, _, cor, giro, titulo, nota, cort = c
    fundo = f'''<div class="q g" style="background:{cor}">
      <div style="position:absolute;left:{VX-22}px;top:{VY-22}px;width:{VW+44}px;height:{VH+110}px;background:#fff;
        transform:rotate({giro}deg);box-shadow:0 30px 60px rgba(0,0,0,.3)"></div></div>'''
    frente = f'''<div class="q">
      <h2 class="tt" style="color:{cort}">{titulo}</h2>
      <i class="fita" style="left:420px;top:{VY-48}px;transform:rotate({-giro*2}deg)"></i>
      <p class="mao" style="left:{VX+10}px;top:{VY+VH+20}px;color:var(--abismo);transform:rotate({giro}deg)">{nota}</p>
      <p class="arroba" style="color:{cort}"><img src="{LOGO}">@onigiridailhagja</p></div>'''
    for nome, html, transp in ((f'{i}-bg', fundo, False), (f'{i}-fg', frente, True)):
        abrir(pg, html)
        pg.locator('.q').screenshot(path=str(TMP / f'{nome}.png'), omit_background=transp)

def final(pg):
    html = f'''<div class="q g" style="background:var(--sol)">
      <p style="position:absolute;left:70px;top:300px;font:800 30px/1 var(--f-marca);letter-spacing:.2em;text-transform:uppercase">Onigiri da Ilha · おにぎり</p>
      <h2 class="tt" style="top:360px;font-size:200px;color:var(--nori)">Peça<br>direto<br><span style="color:var(--hibisco)">com a<br>gente.</span></h2>
      <div style="position:absolute;left:70px;right:70px;top:1260px;background:var(--hibisco);color:#fff;border-radius:999px;padding:34px 44px;
        font:800 54px/1 var(--f-marca);text-transform:uppercase;display:flex;justify-content:space-between;box-shadow:0 10px 0 var(--hibisco-2)"><span>Link na bio</span><span>→</span></div>
      <p class="mao" style="left:80px;top:1440px;color:var(--abismo);transform:rotate(-3deg)">todo dia, 11h à meia-noite · Guarujá</p>
      <p class="arroba"><img src="{LOGO}">@onigiridailhagja</p></div>'''
    abrir(pg, html)
    pg.locator('.q').screenshot(path=str(TMP / 'fim.png'))

def ff(*a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], check=True)

def cena(c):
    i, clipe, ini, dur, _, giro, *_ = c
    # o clipe entra com o mesmo giro do papel; leve zoom contínuo para dar ritmo
    filtro = (f"[1:v]trim=start={ini}:duration={dur},setpts=PTS-STARTPTS,fps=30,scale={VW}:{VH}:force_original_aspect_ratio=increase,"
              f"crop={VW}:{VH},format=rgba,rotate={giro}*PI/180:c=none:ow=rotw({giro}*PI/180):oh=roth({giro}*PI/180)[v];"
              f"[0:v][v]overlay=x={VX}-(overlay_w-{VW})/2:y={VY}-(overlay_h-{VH})/2[a];[a][2:v]overlay=0:0,format=yuv420p[o]")
    ff('-loop', 1, '-t', dur, '-i', TMP / f'{i}-bg.png', '-i', HF / clipe, '-loop', 1, '-t', dur, '-i', TMP / f'{i}-fg.png',
       '-filter_complex', filtro, '-map', '[o]', '-r', 30, '-c:v', 'libx264', '-crf', 20, '-t', dur, TMP / f'{i}.mp4')

def juntar(partes, saida, fade=0.35):
    # transição: as cenas deslizam para a esquerda, como quem passa o dedo no carrossel
    entradas, filtro, ultimo, t = [], '', '0:v', 0.0
    durs = [float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)]).decode()) for p in partes]
    for p in partes: entradas += ['-i', p]
    for k in range(1, len(partes)):
        t += durs[k - 1] - fade
        filtro += f'[{ultimo}][{k}:v]xfade=transition=slideleft:duration={fade}:offset={t:.3f}[x{k}];'
        ultimo = f'x{k}'
    ff(*entradas, '-filter_complex', filtro.rstrip(';'), '-map', f'[{ultimo}]', '-c:v', 'libx264', '-crf', 21,
       '-pix_fmt', 'yuv420p', '-movflags', '+faststart', saida)

with sync_playwright() as p:
    nav = p.chromium.launch(); pg = nav.new_page(viewport={'width': 1080, 'height': 1920})
    for c in CENAS: camadas(pg, c)
    final(pg); nav.close()

for c in CENAS: cena(c)
ff('-loop', 1, '-t', 2.6, '-i', TMP / 'fim.png', '-vf', 'fps=30,format=yuv420p', '-c:v', 'libx264', '-crf', 20, TMP / 'fim.mp4')
juntar([TMP / 's1.mp4', TMP / 's2.mp4', TMP / 's3.mp4', TMP / 's4.mp4', TMP / 'fim.mp4'], OUT / 'reel-feito-hoje.mp4')

# clipes crus (para quem for editar no CapCut/Instagram), comprimidos para a web
for nome in ['v3-prato-sol-b', 'v2-hibisco', 'v1-embalagem-sol', 'v4-nori']:
    ff('-i', HF / f'{nome}.mp4', '-an', '-c:v', 'libx264', '-crf', 23, '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT / f'clipe-{nome}.mp4')
for v in OUT.glob('*.mp4'):
    ff('-ss', 0.6, '-i', v, '-frames:v', 1, '-vf', 'scale=540:-2', '-q:v', 4, v.with_suffix('.jpg'))
print('ok', sorted(x.name for x in OUT.iterdir()))
