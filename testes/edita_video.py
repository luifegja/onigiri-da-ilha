"""Edição de vídeo real do Patrick: estabiliza, trata cor, sobe para 1080x1920, corta, põe textos da marca,
card final e efeitos sonoros licenciados (midia/sfx/, fora do git). Tira a música original (direitos autorais).

Uso: python testes/edita_video.py <video.mp4> <pasta_saida>
Gera: reel-completo.mp4 e story-1..4.mp4 (+ capa .jpg de cada)
"""
import subprocess, sys, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent.parent
SFX = RAIZ / 'midia/sfx'
LOGO = (RAIZ / 'public/assets/logo/logo-512.png').as_uri()
W, H, FPS = 1080, 1920, 30
SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
TMP = OUT / '_tmp'
TMP.mkdir(parents=True, exist_ok=True)


def run(*a):
    subprocess.run([str(x) for x in a], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


# ---------- 1. estabiliza + cor + 1080x1920 ----------
BASE = TMP / 'base.mp4'
if not BASE.exists():
    # vidstab corrompia quadros nos cortes de cena deste vídeo; deshake ficou limpo
    vf = ('deshake=rx=32:ry=32:edge=mirror,crop=iw*0.93:ih*0.93,'
          f'scale={W}:{H}:flags=lanczos,unsharp=5:5:0.6,'
          'eq=contrast=1.07:saturation=1.22:gamma=1.02,colorbalance=rs=.03:gs=.005:bs=-.035:rm=.02:bm=-.02,'
          f'fps={FPS},format=yuv420p')
    run('ffmpeg', '-y', '-v', 'error', '-i', SRC, '-vf', vf, '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', BASE)

# ---------- 2. textos e cards (PNG transparente, fontes da marca) ----------
CSS = '''@import url('https://fonts.googleapis.com/css2?family=Kaushan+Script&family=Barlow+Condensed:wght@700;800&family=Nunito+Sans:wght@700;800&display=swap');
*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;background:transparent;position:relative;overflow:hidden}
.tx{position:absolute;left:0;right:0;top:300px;display:flex;flex-direction:column;align-items:center;gap:14px;text-align:center}
.k{font:400 64px/1 "Kaushan Script",cursive;color:#F5B21B;text-shadow:0 4px 18px rgba(0,0,0,.55)}
.t{font:800 118px/.9 "Barlow Condensed",sans-serif;text-transform:uppercase;color:#fff;background:#0E3B43;padding:18px 34px 22px;border-radius:22px;max-width:960px;box-shadow:0 14px 40px rgba(0,0,0,.35)}
.chip{position:absolute;left:50%;transform:translateX(-50%);bottom:430px;font:800 46px/1 "Barlow Condensed",sans-serif;text-transform:uppercase;letter-spacing:.06em;background:#F5B21B;color:#0A1F24;padding:18px 30px;border-radius:999px;white-space:nowrap;box-shadow:0 10px 30px rgba(0,0,0,.3)}
.fim{position:absolute;inset:0;background:#0E3B43;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:34px;color:#fff;text-align:center}
.fim img{width:380px;height:380px;border-radius:50%;background:#fff;box-shadow:0 0 0 10px #7FD3D0}
.fim .sl{font:400 62px/1.1 "Kaushan Script",cursive;color:#7FD3D0}
.fim .pr{background:#F5B21B;color:#0A1F24;border-radius:30px;padding:22px 44px;transform:rotate(-3deg)}
.fim .pr small{display:block;font:800 44px/1 "Barlow Condensed",sans-serif;text-transform:uppercase;letter-spacing:.06em}
.fim .pr b{font:800 150px/.95 "Barlow Condensed",sans-serif}
.fim .cta{font:800 64px/1 "Barlow Condensed",sans-serif;text-transform:uppercase}
.fim .ar{font:800 46px/1 "Nunito Sans",sans-serif;color:#cfe9e8}
'''
CARDS = {}


def png(nome, corpo):
    CARDS[nome] = TMP / f'{nome}.png'
    return nome, f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{corpo}</body></html>'


def tx(k, t, chip=''):
    return f'<div class="tx">{f"<div class=k>{k}</div>" if k else ""}<div class="t">{t}</div></div>' + (f'<div class="chip">{chip}</div>' if chip else '')


FIM = '''<div class="fim"><img src="%s" alt=""><div class="sl">O sabor do Japão, a alma do Havaí.</div>
<div class="pr"><small>a partir de</small><b>R$ 13,90</b></div><div class="cta">Peça pelo link da bio</div><div class="ar">@onigiridailhagja</div></div>''' % LOGO

PAGS = [
    png('t-recheio', tx('salmão de verdade', 'Recheio feito na hora')),
    png('t-mao', tx('um por um', 'Moldado à mão')),
    png('t-final', tx('', 'Finalização caprichada')),
    png('t-corte', tx('agora corta…', 'Olha esse recheio.')),
    png('t-emb', tx('', 'Embalado um a um')),
    png('t-crec', tx('abre, encaixa a alga e…', 'Crec.')),
    png('s-recheio', tx('salmão de verdade', 'Recheio feito na hora', 'Peça pelo link')),
    png('s-mao', tx('um por um', 'Moldado à mão', 'Peça pelo link')),
    png('s-corte', tx('agora corta…', 'Olha esse recheio.', 'a partir de R$ 13,90')),
    png('s-crec', tx('abre, encaixa a alga e…', 'Crec.', 'Peça pelo link')),
    png('fim', FIM),
]
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': W, 'height': H})
    for nome, html in PAGS:
        h = TMP / f'{nome}.html'
        h.write_text(html, encoding='utf-8')
        pg.goto(h.as_uri(), wait_until='networkidle')
        pg.evaluate('document.fonts.ready')
        pg.wait_for_timeout(150)
        pg.screenshot(path=str(CARDS[nome]), omit_background=(nome != 'fim'))
    b.close()

# ---------- 3. montagem ----------
# segmento: (ini, fim, card ou None, [(sfx, offset_no_segmento, ganho)])
WH = ('crec/whoosh.mp3', 0.0, 0.5)
POP = lambda t=0.35: ('crec/pop.mp3', t, 0.8)
EDICOES = {
    'reel-completo': [
        (0.3, 4.0, 't-recheio', [POP()]),
        (6.0, 9.0, 't-mao', [WH, POP()]),
        (12.0, 14.6, 't-final', [WH, POP()]),
        (18.0, 23.6, 't-corte', [WH, POP(0.5)]),
        (32.0, 35.6, 't-emb', [('crec/rasga.mp3', 0.4, 0.7), POP()]),
        (40.0, 42.2, None, [('crec/rasga.mp3', 0.0, 0.5)]),
        (43.0, 47.6, 't-crec', [WH, POP(0.4), ('crec/mordida.mp3', 1.4, 1.0)]),
        ('fim', 2.8, None, [('crec/bongo.mp3', 0.1, 0.8)]),
    ],
    'story-1-recheio': [(0.3, 5.2, 's-recheio', [POP()]), ('fim', 2.4, None, [('crec/bongo.mp3', 0.1, 0.8)])],
    'story-2-moldado': [(6.0, 9.0, 's-mao', [POP()]), (12.0, 14.6, 's-mao', [WH]), ('fim', 2.4, None, [('crec/bongo.mp3', 0.1, 0.8)])],
    'story-3-corte': [(18.0, 23.6, 's-corte', [POP(0.5)]), ('fim', 2.4, None, [('crec/bongo.mp3', 0.1, 0.8)])],
    'story-4-crec': [(32.0, 35.6, 's-crec', [('crec/rasga.mp3', 0.4, 0.7), POP()]), (43.0, 47.6, 's-crec', [WH, ('crec/mordida.mp3', 1.4, 1.0)]),
                     ('fim', 2.4, None, [('crec/bongo.mp3', 0.1, 0.8)])],
}


def segmento(i, seg, nome):
    """Renderiza um segmento em TMP com o card por cima (entra com fade)."""
    out = TMP / f'{nome}-{i}.mp4'
    if seg[0] == 'fim':
        d = seg[1]
        vf = (f"scale=w='{W}*(1+0.04*t/{d})':h=-1:eval=frame,crop={W}:{H},fade=in:st=0:d=0.25,format=yuv420p")
        run('ffmpeg', '-y', '-v', 'error', '-loop', '1', '-t', d, '-i', CARDS['fim'], '-vf', vf, '-r', FPS, '-c:v', 'libx264', '-crf', '17', out)
        return out, d
    ini, fim, card, _ = seg
    d = round(fim - ini, 3)
    if card:
        fc = (f'[1:v]format=rgba,fade=in:st=0.15:d=0.3:alpha=1[o];'
              f'[0:v][o]overlay=0:0:shortest=1,format=yuv420p[v]')
        run('ffmpeg', '-y', '-v', 'error', '-ss', ini, '-t', d, '-i', BASE, '-loop', '1', '-t', d, '-i', CARDS[card],
            '-filter_complex', fc, '-map', '[v]', '-r', FPS, '-c:v', 'libx264', '-crf', '17', out)
    else:
        run('ffmpeg', '-y', '-v', 'error', '-ss', ini, '-t', d, '-i', BASE, '-vf', 'format=yuv420p',
            '-r', FPS, '-c:v', 'libx264', '-crf', '17', out)
    return out, d


for nome, segs in EDICOES.items():
    partes, t, sons = [], 0.0, []
    for i, seg in enumerate(segs):
        arq, d = segmento(i, seg, nome)
        partes.append(arq)
        for s, off, g in seg[3]:
            sons.append((SFX / s, t + off, g))
        t += d
    video = TMP / f'{nome}-v.mp4'
    ent = [x for q in partes for x in ('-i', q)]
    cc = ''.join(f'[{k}:v]setsar=1,fps={FPS},format=yuv420p[p{k}];' for k in range(len(partes)))
    cc += ''.join(f'[p{k}]' for k in range(len(partes))) + f'concat=n={len(partes)}:v=1:a=0[v]'
    run('ffmpeg', '-y', '-v', 'error', *ent, '-filter_complex', cc, '-map', '[v]', '-c:v', 'libx264', '-crf', '20',
        '-maxrate', '7M', '-bufsize', '14M', '-preset', 'slow', '-profile:v', 'high', '-pix_fmt', 'yuv420p', video)
    ins, fcs = [], []
    for k, (s, off, g) in enumerate(sons):
        ins += ['-i', s]
        ms = int(off * 1000)
        fcs.append(f'[{k + 1}:a]volume={g},adelay={ms}|{ms}[a{k}]')
    mix = ''.join(f'[a{k}]' for k in range(len(sons)))
    fc = ';'.join(fcs) + f';{mix}amix=inputs={len(sons)}:normalize=0:duration=longest,apad,atrim=0:{t:.3f},loudnorm=I=-16:TP=-1.5[a]'
    final = OUT / f'{nome}.mp4'
    run('ffmpeg', '-y', '-v', 'error', '-i', video, *ins, '-filter_complex', fc, '-map', '0:v', '-map', '[a]',
        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-t', f'{t:.3f}', final)
    run('ffmpeg', '-y', '-v', 'error', '-ss', '1.0', '-i', final, '-frames:v', '1', '-q:v', '3', OUT / f'{nome}.jpg')
    print(nome, f'{t:.1f}s')
