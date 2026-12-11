"""Desconstruir um video de referencia de VFX. Requer ffmpeg/ffprobe no PATH, numpy e Pillow.
Saida sempre fora do repositorio (quadros de terceiros nao entram aqui).

  python quadros.py energia VIDEO SAIDA.png
      curva de brilho medio e de mudanca entre quadros (video inteiro); lista os picos
      no terminal: e la que estao antecipacao, impacto e dissipacao.
  python quadros.py folha VIDEO SAIDA.png --inicio 12.3 --fim 13.1 [--fps 30]
                    [--recorte x,y,l,a] [--colunas 6] [--largura 320]
      folha de contato do trecho, cada quadro com numero e tempo. --recorte amplia uma
      regiao (em pixels do video) para estudar detalhe, como uma rachadura.
"""
import argparse
import json
import os
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw


def info(video):
    s = json.loads(subprocess.run(
        ['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
         'stream=width,height,avg_frame_rate:format=duration', '-of', 'json', video],
        check=True, capture_output=True, text=True).stdout)
    n, d = s['streams'][0]['avg_frame_rate'].split('/')
    assert int(d) > 0, 'fps desconhecido'
    return {'largura': s['streams'][0]['width'], 'altura': s['streams'][0]['height'],
            'fps': int(n) / int(d), 'duracao': float(s['format']['duration'])}


def ler(video, inicio=0.0, fim=None, fps=None, recorte=None, largura=None):
    """Quadros do trecho como lista de arrays RGB uint8 e o fps usado."""
    vi = info(video)
    fps = fps or vi['fps']
    filtros = [f'fps={fps}']
    if recorte:
        x, y, w, h = recorte
        filtros.append(f'crop={w}:{h}:{x}:{y}')
    if largura:
        filtros.append(f'scale={largura}:-2')
    with tempfile.TemporaryDirectory() as tmp:
        cmd = ['ffmpeg', '-v', 'error', '-ss', str(inicio)]
        if fim is not None:
            cmd += ['-to', str(fim)]
        cmd += ['-i', video, '-vf', ','.join(filtros), os.path.join(tmp, '%06d.png')]
        subprocess.run(cmd, check=True)
        nomes = sorted(os.listdir(tmp))
        return [np.array(Image.open(os.path.join(tmp, n)).convert('RGB')) for n in nomes], fps


def energia(video, saida):
    vi = info(video)
    qs, fps = ler(video, largura=160)  # shortcut: tudo na RAM a 160 px; vídeo de muitos minutos pede streaming
    assert qs, 'ffmpeg não gerou quadros'
    g = np.array([q.astype(np.float32).mean() for q in qs])
    d = np.array([0.0] + [np.abs(a.astype(np.float32) - b).mean() for a, b in zip(qs[1:], qs)])
    L, A = max(len(qs), 600), 300
    img = Image.new('RGB', (L, A * 2 + 20), (16, 16, 20))
    dr = ImageDraw.Draw(img)
    for k, (serie, cor, y0) in enumerate(((g, (255, 200, 80), 0), (d, (80, 200, 255), A + 20))):
        s = serie / max(serie.max(), 1e-6)
        x = np.linspace(0, L - 1, len(s))
        dr.line(list(zip(x, y0 + A - 1 - s * (A - 10))), fill=cor, width=1)
        dr.text((4, y0 + 2), ('brilho medio' if k == 0 else 'mudanca entre quadros'), fill=cor)
    for t in range(int(vi['duracao']) + 1):  # marca de 1 s
        xt = t * fps / max(len(qs) - 1, 1) * (L - 1)
        dr.line([(xt, A * 2 + 12), (xt, A * 2 + 20)], fill=(120, 120, 120))
    img.save(saida)
    # picos de mudanca: maximos locais acima de media + 2 desvios, separados por 0,25 s
    lim, picos, ultimo = d.mean() + 2 * d.std(), [], -1e9
    for i in np.argsort(-d):
        if d[i] <= lim:
            break
        if all(abs(i - p) > fps * 0.25 for p in picos):
            picos.append(int(i))
    for i in sorted(picos):
        print(f'pico quadro {round(i / fps * vi["fps"])} t={i / fps:.3f}s mudanca={d[i]:.1f} brilho={g[i]:.1f}')
    return sorted(picos)


def folha(video, saida, inicio, fim, fps=None, recorte=None, colunas=6, largura=320):
    vi = info(video)
    qs, fps = ler(video, inicio, fim, fps, recorte, largura)
    assert qs, 'trecho vazio'
    h, w = qs[0].shape[:2]
    linhas = (len(qs) + colunas - 1) // colunas
    img = Image.new('RGB', (colunas * (w + 4), linhas * (h + 18)), (255, 0, 255))
    dr = ImageDraw.Draw(img)
    for k, q in enumerate(qs):
        r, c = divmod(k, colunas)
        x, y = c * (w + 4), r * (h + 18)
        img.paste(Image.fromarray(q), (x, y + 16))
        t = inicio + k / fps
        dr.rectangle([x, y, x + w, y + 15], fill=(0, 0, 0))
        dr.text((x + 3, y + 2), f'q{round(t * vi["fps"])}  {t:.3f}s', fill=(255, 255, 255))
    img.save(saida)
    return len(qs)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('modo', choices=['energia', 'folha'])
    p.add_argument('video')
    p.add_argument('saida')
    p.add_argument('--inicio', type=float, default=0.0)
    p.add_argument('--fim', type=float)
    p.add_argument('--fps', type=float)
    p.add_argument('--recorte', type=lambda s: [int(v) for v in s.split(',')])
    p.add_argument('--colunas', type=int, default=6)
    p.add_argument('--largura', type=int, default=320)
    a = p.parse_args()
    if a.modo == 'energia':
        energia(a.video, a.saida)
    else:
        assert a.fim is not None, '--fim e obrigatorio na folha'
        print(folha(a.video, a.saida, a.inicio, a.fim, a.fps, a.recorte, a.colunas, a.largura), 'quadros')
