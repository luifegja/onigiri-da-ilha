"""Gera os arquivos de download do estúdio de conteúdo a partir de public/conteudo/posts.json.

- baixar/<post>.zip: slides em JPG 1080 (numerados) ou o vídeo MP4, mais legenda.txt
- baixar/foto-*.jpg: fotos avulsas em JPG (o Instagram aceita melhor que WebP)
- baixar/anuncios.zip e baixar/tudo-onigiri-da-ilha.zip
Uso: python testes/empacotar_conteudo.py
"""
import json, zipfile
from pathlib import Path
from PIL import Image

C = Path(__file__).resolve().parent.parent / 'public/conteudo'
B = C / 'baixar'; B.mkdir(exist_ok=True)
d = json.loads((C / 'posts.json').read_text(encoding='utf-8'))

def jpg(src):
    p = (C / src).resolve()
    if p.suffix == '.webp':
        im = Image.open(p).convert('RGB'); w = 1080
        im = im.resize((w, im.height * w // im.width), Image.LANCZOS)
        out = p.with_suffix('.jpg'); return im, out
    return None, p

todos = zipfile.ZipFile(B / 'tudo-onigiri-da-ilha.zip', 'w', zipfile.ZIP_STORED)
for k, post in enumerate(d['posts'], 1):
    pasta = f"{k:02d}-{post['id']}"
    leg = post['legenda'] + ('\n\nDica: ' + post['dica'] if post.get('dica') else '') + '\n'
    if post['tipo'] == 'foto':
        im, orig = jpg(post['slides'][0]); destino = C / post['baixar']
        if im is None: im = Image.open(orig).convert('RGB')  # peça já em JPG (img/p*.jpg)
        im.save(destino, quality=92)
        todos.write(destino, f'{pasta}/{destino.name}')
    else:
        arquivos = [C / s for s in post['slides']] if post['tipo'] == 'carrossel' else [C / post['src'], C / post['capa']]
        with zipfile.ZipFile(C / post['zip'], 'w', zipfile.ZIP_STORED) as z:
            for n, a in enumerate(arquivos, 1):
                nome = f'{n:02d}-{a.name}' if post['tipo'] == 'carrossel' else ('capa-' + a.name if a.suffix == '.jpg' else a.name)
                z.write(a, nome); todos.write(a, f'{pasta}/{nome}')
            z.writestr('legenda.txt', leg)
    todos.writestr(f'{pasta}/legenda.txt', leg)

with zipfile.ZipFile(B / 'anuncios.zip', 'w', zipfile.ZIP_STORED) as z:
    for a in d['anuncios']:
        f = C / a['src']; nome = f"{a['id']}-{a['tipo']}{f.suffix}"
        txt = f"{a['titulo']}\nBotão: {a['botao']}\n\n{a['legenda']}\n"
        z.write(f, nome); z.writestr(f"{a['id']}-texto.txt", txt)
        todos.write(f, f'anuncios/{nome}'); todos.writestr(f"anuncios/{a['id']}-texto.txt", txt)
todos.close()
for f in sorted(B.iterdir()): print(f.name, f.stat().st_size // 1024, 'KB')
