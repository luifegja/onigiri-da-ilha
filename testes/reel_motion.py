"""Reels em motion COM SOM (1080x1920, 30 fps): HTML + CSS animado capturado quadro a quadro (Playwright)
e mixado no ffmpeg com efeitos sonoros reais (Epidemic Sound via Higgsfield, em midia/sfx/<reel>/, fora do git).
Sem IA de imagem: só fotos reais, o adesivo de Natal do Patrick e tipografia.

Uso: python testes/reel_motion.py [crec|natal]  → public/conteudo/video/reel-<nome>.mp4 (+ capa .jpg)
"""
import shutil, subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent.parent
OUT = RAIZ / 'public/conteudo/video'
A = RAIZ / 'public/assets'
SFX = RAIZ / 'midia/sfx'
FPS = 30
f = lambda p: (A / p).as_uri()

BASE = '''*{margin:0;box-sizing:border-box}
.q{position:relative;width:1080px;height:1920px;overflow:hidden;background:var(--nori)}
.q::after{content:"";position:absolute;inset:0;background:var(--grao);mix-blend-mode:multiply;opacity:.14;z-index:90;pointer-events:none}
.c{position:absolute;inset:0;opacity:0}
.t{position:absolute;font:800 180px/.86 var(--f-marca);text-transform:uppercase}
.eb{position:absolute;font:800 40px/1 var(--f-marca);letter-spacing:.2em;text-transform:uppercase}
.mao{position:absolute;font:400 70px/1.05 var(--f-mao)}
.txt{position:absolute;font:700 52px/1.25 var(--f-texto)}
.papel{position:absolute;background:#fff;padding:20px 20px 70px;box-shadow:0 30px 60px rgba(0,0,0,.3)}
.papel img{display:block;width:100%;height:100%;object-fit:cover}
.papel figcaption{position:absolute;left:26px;bottom:16px;font:400 40px/1 var(--f-mao);color:var(--abismo)}
.etq{position:absolute;background:#fff;color:var(--nori);border:5px solid var(--nori);font-family:var(--f-marca)}
.etq .top{display:flex;justify-content:space-between;background:var(--nori);color:#fff;padding:10px 20px;font:800 30px/1 var(--f-marca);letter-spacing:.14em}
.etq .top .jp{font:700 32px/1 var(--f-jp)}
.etq .nm{padding:18px 22px 4px;font:800 72px/1 var(--f-marca);text-transform:uppercase}
.etq .ds{padding:0 22px 22px;font:600 32px/1.25 var(--f-texto);color:#3a5258}
.arroba{position:absolute;display:flex;gap:20px;align-items:center;font:800 44px/1 var(--f-marca);letter-spacing:.06em}
.arroba img{width:96px;height:96px;border-radius:50%}
@keyframes cena{0%{opacity:0}2%{opacity:1}98%{opacity:1}100%{opacity:0}}
@keyframes sobe{0%{opacity:0;transform:translateY(90px) rotate(var(--r,0deg))}100%{opacity:1;transform:translateY(0) rotate(var(--r,0deg))}}
@keyframes bate{0%{opacity:0;transform:scale(1.9) rotate(var(--r,0deg))}60%{opacity:1;transform:scale(.94) rotate(var(--r,0deg))}100%{opacity:1;transform:scale(1) rotate(var(--r,0deg))}}
@keyframes cai{0%{transform:translateY(-1500px) rotate(18deg)}75%{transform:translateY(20px) rotate(var(--r,0deg))}100%{transform:translateY(0) rotate(var(--r,0deg))}}
@keyframes entraD{0%{transform:translateX(1300px) rotate(10deg)}80%{transform:translateX(-20px) rotate(var(--r,0deg))}100%{transform:translateX(0) rotate(var(--r,0deg))}}
@keyframes gira{0%{transform:scale(0) rotate(-200deg)}70%{transform:scale(1.08) rotate(var(--r,0deg))}100%{transform:scale(1) rotate(var(--r,0deg))}}
@keyframes cola{0%{transform:translate(500px,-900px) scale(1.6) rotate(40deg)}85%{transform:translate(0,0) scale(.92) rotate(var(--r,0deg))}100%{transform:translate(0,0) scale(1) rotate(var(--r,0deg))}}
@keyframes treme{0%,100%{transform:translate(0,0)}10%{transform:translate(-26px,14px)}20%{transform:translate(22px,-18px)}30%{transform:translate(-18px,-10px)}40%{transform:translate(16px,18px)}50%{transform:translate(-10px,8px)}60%{transform:translate(8px,-6px)}70%{transform:translate(-4px,4px)}}
@keyframes pulsa{0%,100%{transform:scale(1)}50%{transform:scale(1.08)}}
@keyframes onda{0%{opacity:.9;transform:scale(.6)}100%{opacity:0;transform:scale(1.6)}}
@keyframes zoom{0%{transform:scale(1) rotate(var(--r,0deg))}100%{transform:scale(1.1) rotate(var(--r,0deg))}}
@keyframes raio{0%{opacity:0;transform:scaleX(.1)}30%{opacity:1;transform:scaleX(1)}100%{opacity:0;transform:scaleX(1.3)}}
'''


def a(nome, ini, dur, ease='cubic-bezier(.2,.9,.3,1.2)'):
    """animation-shorthand com fill both"""
    return f'animation:{nome} {dur}s {ease} {ini}s both'


def cena(ini, fim, cor, corpo, extra=''):
    return f'<div class="c" style="background:{cor};{a("cena", ini, fim - ini, "linear")};{extra}">{corpo}</div>'


# ======================== REEL 1 · "Ouviu?" (crocância, ASMR) ========================
def reel_crec():
    D = 13.0
    raios = ''.join(f'<i style="position:absolute;left:540px;top:1180px;width:420px;height:14px;border-radius:7px;background:var(--sol);transform-origin:0 50%;rotate:{g}deg;{a("raio", 5.6, .7, "ease-out")}"></i>' for g in range(0, 360, 30))
    html = (
        cena(0, 2.1, 'var(--abismo)', f'''
          <p class="eb" style="left:90px;top:520px;color:var(--mar-claro)">Antes de tudo</p>
          <h1 class="t" style="left:84px;top:600px;color:var(--arroz);font-size:220px;{a("bate", .15, .5)}">Aumenta<br><span style="color:var(--sol)">o som.</span></h1>
          <div style="position:absolute;left:400px;top:1220px;width:280px;height:280px">
            <svg viewBox="0 0 100 100" style="position:absolute;inset:0;{a("pulsa", .4, .8, "ease-in-out")};animation-iteration-count:3"><path d="M18 38h16l20-16v56L34 62H18z" fill="#FBF7EE"/></svg>
            <i style="position:absolute;inset:0;border:8px solid var(--sol);border-radius:50%;{a("onda", .5, .9, "ease-out")}"></i>
            <i style="position:absolute;inset:0;border:8px solid var(--sol);border-radius:50%;{a("onda", 1.1, .9, "ease-out")}"></i>
          </div>'''),
        cena(2.1, 4.7, 'var(--sol)', f'''
          <p class="eb" style="left:90px;top:200px;color:var(--abismo)">Primeiro</p>
          <h2 class="t" style="left:84px;top:270px;color:var(--nori);{a("sobe", 2.2, .4)}">Puxa a<br>fitinha…</h2>
          <figure class="papel" style="--r:-4deg;left:170px;top:760px;width:740px;height:900px;{a("cai", 2.15, .55)}"><img src="{f("fotos/retrato-embalagem-1200.webp")}"><figcaption>a fitinha vermelha</figcaption></figure>
          <div style="position:absolute;inset:0;{a("treme", 2.9, .5, "linear")}"></div>'''),
        cena(4.7, 7.5, 'var(--hibisco)', f'''
          <div style="position:absolute;inset:0;{a("treme", 5.6, .55, "linear")}">
            <figure class="papel" style="--r:3deg;left:110px;top:520px;width:860px;height:1000px;{a("zoom", 4.7, 2.8, "linear")}"><img src="{f("fotos/nori-areia-1200.webp")}"></figure>
            {raios}
            <h2 class="t" style="--r:-8deg;left:120px;top:1000px;color:#fff;font-size:330px;text-shadow:0 14px 0 var(--hibisco-2);{a("bate", 5.55, .35)}">Crec.</h2>
          </div>
          <p class="eb" style="left:90px;top:300px;color:#fff;{a("sobe", 4.8, .4)}">Agora morde</p>'''),
        cena(7.5, 10.3, 'var(--mar)', f'''
          <p class="eb" style="left:90px;top:300px;color:var(--sol-claro)">Por que estala?</p>
          <p class="txt" style="left:90px;top:380px;width:900px;color:#fff;font-size:70px;line-height:1.15;{a("sobe", 7.6, .45)}">A alga só encosta no arroz <span style="color:var(--sol-claro)">na hora que você abre.</span></p>
          <figure class="papel" style="--r:-3deg;left:190px;top:900px;width:700px;height:720px;{a("sobe", 8.0, .5)}"><img src="{f("fotos/onigiri-nori-1200.webp")}"><figcaption>crocante até o fim</figcaption></figure>'''),
        cena(10.3, D, 'var(--abismo)', f'''
          <img src="{f("logo/logo-512.png")}" style="position:absolute;left:390px;top:330px;width:300px;border-radius:50%;box-shadow:0 0 0 10px #fff;{a("gira", 10.35, .6)}">
          <h2 class="t" style="left:84px;top:760px;color:var(--arroz);font-size:150px;{a("sobe", 10.8, .4)}">7 sabores.</h2>
          <h2 class="t" style="left:84px;top:900px;color:var(--sol);font-size:150px;{a("sobe", 11.1, .4)}">Todo dia.</h2>
          <p class="mao" style="left:90px;top:1120px;color:var(--mar-claro);transform:rotate(-4deg);{a("sobe", 11.5, .4)}">das 11h à meia-noite</p>
          <p class="arroba" style="left:90px;bottom:260px;color:#fff;{a("sobe", 11.8, .4)}"><img src="{f("logo/avatar.png")}">peça pelo link da bio</p>''')
    )
    sons = [  # (arquivo, quando entra, volume, corte inicial, duração)
        ('whoosh', 0.0, .8, 0, None),
        ('rasga', 2.55, 1.0, 0, 1.3),            # embalagem rasgando quando a foto cai
        ('mordida', 5.6 - 0.17, 1.6, 2.2, None),  # pico do "crec" (2,37 s no arquivo) cai junto do CREC na tela
        ('mastiga', 6.2, .9, 4.0, 4.0),           # mastigada crocante por baixo da explicação
        ('whoosh', 7.45, .5, 0, None),
        ('bongo', 10.3, .8, 0, None),
        ('pop', 10.8 - .45, .8, 0, None), ('pop', 11.1 - .45, .8, 0, None),
    ]
    return 'crec', D, html, sons, 5.75, 2.6


# ======================== REEL 2 · "Natal na Ilha" ========================
def reel_natal():
    D = 13.5
    html = (
        cena(0, 2.7, 'var(--hibisco)', f'''
          <p class="eb" style="left:90px;top:260px;color:#fff">Edição de Natal</p>
          <h1 class="t" style="left:84px;top:330px;color:#fff;font-size:230px;{a("bate", .2, .45)}">Natal<br><span style="color:var(--sol-claro)">na Ilha.</span></h1>
          <img src="{f("fotos/adesivo-natal.png")}" style="--r:6deg;position:absolute;left:180px;top:880px;width:720px;filter:drop-shadow(0 30px 40px rgba(0,0,0,.3));{a("gira", 1.0, .7)}">'''),
        cena(2.7, 5.8, 'var(--arroz)', f'''
          <p class="txt" style="left:90px;top:230px;width:900px;color:var(--nori);font-size:66px;line-height:1.15;{a("sobe", 2.8, .45)}">Em dezembro, cada onigiri sai com <span style="background:linear-gradient(transparent 58%,var(--sol) 58%,var(--sol) 92%,transparent 92%)">o adesivo de Natal.</span></p>
          <figure class="papel" style="--r:-4deg;left:150px;top:640px;width:700px;height:860px;{a("entraD", 2.75, .6)}"><img src="{f("fotos/onigiri-embalagem-1200.webp")}" style="object-position:50% 40%"><figcaption>embalado um a um</figcaption></figure>
          <img src="{f("fotos/adesivo-natal.png")}" style="--r:-8deg;position:absolute;left:600px;top:1250px;width:400px;filter:drop-shadow(0 18px 24px rgba(0,0,0,.3));{a("cola", 3.6, .65, "cubic-bezier(.3,.7,.3,1)")}">'''),
        cena(5.8, 8.8, 'var(--sol)', f'''
          <p class="eb" style="left:90px;top:300px;color:var(--abismo)">Cabe em toda festa</p>
          <h2 class="t" style="left:84px;top:420px;color:var(--nori);font-size:200px;{a("bate", 6.0, .35)}">Ceia.</h2>
          <h2 class="t" style="left:84px;top:680px;color:var(--hibisco);font-size:170px;{a("bate", 6.7, .35)}">Amigo<br>secreto.</h2>
          <h2 class="t" style="left:84px;top:1090px;color:var(--abismo);font-size:150px;{a("bate", 7.4, .35)}">Confrater-<br>nização.</h2>'''),
        cena(8.8, 11.2, 'var(--mar)', f'''
          <p class="eb" style="left:90px;top:300px;color:var(--sol-claro)">Pra 25 pessoas ou mais</p>
          <div class="etq" style="--r:-3deg;left:110px;top:520px;width:860px;{a("entraD", 8.85, .55)}">
            <div class="top"><span>KIT FESTA</span><span class="jp">パーティー</span></div>
            <div class="nm">25 onigiris</div><div class="ds">embalados um a um, com o adesivo de Natal. Peça com 24 h de antecedência.</div></div>
          <img src="{f("fotos/adesivo-natal-600.webp")}" style="--r:8deg;position:absolute;left:620px;top:1050px;width:340px;{a("gira", 9.6, .5)}">
          <h2 class="t" style="--r:-6deg;left:110px;top:1180px;color:#fff;font-size:200px;{a("bate", 10.3, .3)}">Crec.</h2>'''),
        cena(11.2, D, 'var(--abismo)', f'''
          <img src="{f("logo/logo-512.png")}" style="position:absolute;left:390px;top:330px;width:300px;border-radius:50%;box-shadow:0 0 0 10px #fff;{a("gira", 11.25, .6)}">
          <h2 class="t" style="left:84px;top:760px;color:var(--arroz);font-size:140px;{a("sobe", 11.6, .4)}">Garante o seu</h2>
          <h2 class="t" style="left:84px;top:890px;color:var(--sol);font-size:140px;{a("sobe", 11.85, .4)}">antes do dia 24.</h2>
          <p class="arroba" style="left:90px;bottom:260px;color:#fff;{a("sobe", 12.2, .4)}"><img src="{f("logo/avatar.png")}">peça pelo link da bio</p>''')
    )
    sons = [
        ('sinos', 0.0, .45, 0, D),                  # cama de sinos o vídeo todo
        ('pop', 0.25 - .45, 1.0, 0, None), ('pop', 1.1 - .45, 1.0, 0, None),
        ('whoosh', 2.75 - .6, .7, 0, None),
        ('adesivo', 4.2 - 1.34, 1.0, 0, None),      # adesivo "colando" na foto
        ('pop', 6.05 - .45, 1.0, 0, None), ('pop', 6.75 - .45, 1.0, 0, None), ('pop', 7.45 - .45, 1.0, 0, None),
        ('whoosh', 8.85 - .6, .7, 0, None),
        ('caixa', 9.3 - .33, .8, 0, None),         # caixa registradora quando o kit entra
        ('crec', 10.13, 1.5, 0, 1.4),              # mordida crocante: os dois estalos (0,07 e 0,37 s) caem no bate do "Crec."
        ('pop', 11.3 - .45, .8, 0, None),
    ]
    return 'natal', D, html, sons, 3.9, 1.5


def gerar(nome, D, corpo, sons, t_capa, ganho=1.0):
    tmp = RAIZ / f'testes/.reels/{nome}'; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
    pag = tmp / 'reel.html'
    pag.write_text(f'<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="{f("ds.css")}"><style>{BASE}</style></head>'
                   f'<body><div class="q">{corpo}</div></body></html>', encoding='utf-8')
    with sync_playwright() as p:
        nav = p.chromium.launch(); pg = nav.new_page(viewport={'width': 1080, 'height': 1920})
        pg.goto(pag.as_uri(), wait_until='networkidle'); pg.evaluate('document.fonts.ready')
        pg.evaluate('document.getAnimations().forEach(a => a.pause())')
        for k in range(int(FPS * D)):
            pg.evaluate(f'document.getAnimations().forEach(a => a.currentTime = {k * 1000 / FPS})')
            pg.screenshot(path=str(tmp / f'f{k:04d}.jpg'), type='jpeg', quality=92)
        nav.close()
    mudo = tmp / 'mudo.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', str(tmp / 'f%04d.jpg'), '-c:v', 'libx264', '-crf', '19',
                    '-pix_fmt', 'yuv420p', str(mudo)], check=True)
    # mixagem: cada som entra no seu tempo (adelay), soma sem normalizar, limitador e fade no fim
    args, filt = ['ffmpeg', '-v', 'error', '-y', '-i', str(mudo)], []
    for i, (arq, quando, vol, corte, dur) in enumerate(sons, start=1):
        quando = max(0.0, quando)
        args += ['-ss', str(corte)] + (['-t', str(dur)] if dur else []) + ['-i', str(SFX / nome / f'{arq}.mp3')]
        ms = int(quando * 1000)
        filt.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[s{i}]')
    n = len(sons)
    filt.append(''.join(f'[s{i}]' for i in range(1, n + 1)) + f'amix=inputs={n}:normalize=0:dropout_transition=0,volume={ganho},'
                f'alimiter=limit=0.89,apad,atrim=0:{D},afade=t=out:st={D - 0.7}:d=0.7[mix]')
    final = OUT / f'reel-{nome}.mp4'
    args += ['-filter_complex', ';'.join(filt), '-map', '0:v', '-map', '[mix]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
             '-shortest', '-movflags', '+faststart', str(final)]
    subprocess.run(args, check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t_capa), '-i', str(final), '-frames:v', '1', '-vf', 'scale=540:-2', '-q:v', '4',
                    str(OUT / f'reel-{nome}.jpg')], check=True)
    print('ok', final.name)


if __name__ == '__main__':
    quais = sys.argv[1:] or ['crec', 'natal']
    for q in quais:
        gerar(*{'crec': reel_crec, 'natal': reel_natal}[q]())
