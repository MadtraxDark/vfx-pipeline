"""Monta o alfa das texturas exportadas da Unreal e grava as versoes finais.
Uso: python montar_alfa.py PASTA_ENTRADA PASTA_SAIDA [prefixo, padrao vfx_]
Grava PREFIXO_MAIUSCULO + nome + .png em PASTA_SAIDA, que deve ser outra pasta
(no Windows, vfx_x.png e VFX_x.png sao o mesmo arquivo)."""
import os
import sys
import numpy as np
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
pre = sys.argv[3] if len(sys.argv) > 3 else 'vfx_'
assert os.path.abspath(src) != os.path.abspath(out), 'PASTA_SAIDA deve ser diferente de PASTA_ENTRADA'
os.makedirs(out, exist_ok=True)
for n in ['detalhe', 'warp', 'clarao', 'anel', 'brasa']:
    a = np.array(Image.open(os.path.join(src, f'{pre}{n}.png')).convert('RGBA')).astype(np.float32)
    if n in ('detalhe', 'warp'):
        a[..., 3] = 255
        # 0,5 (128) = sem deslocamento; perto de 188 indica gamma sRGB aplicado no export
        if n == 'warp':
            if not all(90 < a[..., i].mean() < 165 for i in (0, 1)):
                print('AVISO: warp com R/G longe de 128; confira o gamma do export', file=sys.stderr)
            else:
                # o ruido finito deixa a media fora de 128, o que empurra as particulas para um lado
                for i in (0, 1):
                    a[..., i] = np.clip(a[..., i] + 127.5 - a[..., i].mean(), 0, 255)
    else:
        g = a[..., 0] / 255
        h, w = g.shape
        y, x = np.mgrid[0:h, 0:w]
        r = np.hypot((x + 0.5) / w * 2 - 1, (y + 0.5) / h * 2 - 1)
        if n == 'brasa':
            # sem ganho: o alfa precisa variar para o AlphaErosion dissolver aos poucos
            g = g * np.clip((0.92 - r) / 0.45, 0, 1)
        g = g * np.clip((1.0 - r) / 0.06, 0, 1)
        a[..., :3] = 255
        a[..., 3] = g * 255
    Image.fromarray(a.round().astype(np.uint8), 'RGBA').save(os.path.join(out, f'{pre.upper()}{n}.png'), optimize=True)
