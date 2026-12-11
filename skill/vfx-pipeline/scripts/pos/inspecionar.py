"""Folha de contato e metricas das texturas, para aprovar no olho antes do upload.
Uso: python inspecionar.py PASTA_BRUTAS PASTA_FINAIS SAIDA.png [prefixo, padrao vfx_]
Colunas: bruta | alfa sobre xadrez | tingida sobre fundo escuro | alfa (ou 2x2 nas tileaveis)."""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

LADO = 384
TILEAVEIS = ('detalhe', 'warp')

src, fin, saida = sys.argv[1:4]
pre = sys.argv[4] if len(sys.argv) > 4 else 'vfx_'


def sobre(rgba, fundo, tinta=(1, 1, 1)):
    cor = rgba[..., :3] * np.array(tinta) * rgba[..., 3:] + fundo * (1 - rgba[..., 3:])
    return Image.fromarray((np.clip(cor, 0, 1) * 255).astype(np.uint8))


y, x = np.mgrid[0:LADO, 0:LADO]
xadrez = np.where(((x // 16 + y // 16) % 2)[..., None] == 0, 0.35, 0.55)
linhas = []
for n in ['detalhe', 'warp', 'clarao', 'anel', 'brasa']:
    bruta = Image.open(os.path.join(src, f'{pre}{n}.png')).convert('RGB')
    final = Image.open(os.path.join(fin, f'{pre.upper()}{n}.png')).convert('RGBA')
    al = np.array(final.resize((LADO, LADO))) / 255
    tinta = (1, 1, 1) if n in TILEAVEIS else (1, 0.55, 0.15)
    if n in TILEAVEIS:
        quarta = Image.new('RGB', (final.width * 2, final.height * 2))
        for i in range(2):
            for j in range(2):
                quarta.paste(final.convert('RGB'), (i * final.width, j * final.height))
    else:
        quarta = final.getchannel('A').convert('RGB')
    colunas = [bruta.resize((LADO, LADO), Image.NEAREST), sobre(al, xadrez),
               sobre(al, np.array((0.08, 0.09, 0.12)), tinta), quarta.resize((LADO, LADO))]
    linha = Image.new('RGB', (LADO * 4 + 24, LADO), (255, 0, 255))
    for i, c in enumerate(colunas):
        linha.paste(c, (i * (LADO + 8), 0))
    ImageDraw.Draw(linha).text((4, 4), n, fill=(0, 255, 0))
    linhas.append(linha)

    g = np.array(bruta, dtype=float)
    a = np.array(final, dtype=float)[..., 3] / 255
    m = {'lado': final.width, 'media_rgb': [int(g[..., i].mean()) for i in range(3)]}
    if n in TILEAVEIS:
        # salto entre bordas opostas dividido pelo salto entre vizinhos; perto de 1 = sem emenda
        for eixo, nome in ((1, 'x'), (0, 'y')):
            borda = np.abs(np.take(g, 0, axis=eixo) - np.take(g, -1, axis=eixo)).mean()
            m[f'emenda_{nome}'] = round(float(borda / np.abs(np.diff(g, axis=eixo)).mean()), 2)
    else:
        bordas = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
        ys, xs = np.nonzero(a > 8 / 255)
        raio = np.hypot((xs + .5) / a.shape[1] * 2 - 1, (ys + .5) / a.shape[0] * 2 - 1)
        m.update(alfa_max=round(float(a.max()), 2), alfa_na_borda=round(float(bordas.max()), 3),
                 cobertura=round(float((a > 8 / 255).mean()), 2), raio_max=round(float(raio.max()), 2),
                 alfa_saturado=round(float((a > .99).mean()), 3))
    print(n, m)

folha = Image.new('RGB', (linhas[0].width, (LADO + 8) * len(linhas)), (255, 0, 255))
for i, linha in enumerate(linhas):
    folha.paste(linha, (0, i * (LADO + 8)))
folha.save(saida)
