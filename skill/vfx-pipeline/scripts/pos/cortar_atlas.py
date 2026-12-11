"""Corta uma spritesheet em quadros separados (para FlipbookMalha.luau, que troca a
imagem inteira da malha a cada quadro).
Uso: python cortar_atlas.py atlas.png pasta_saida COLUNAS [LINHAS] [--pular-vazios]
Saida: quadro_01.png, quadro_02.png, ... (da esquerda para a direita, de cima para baixo).
--pular-vazios descarta os quadros transparentes do fim (os do meio ficam, para manter o tempo)."""
import os
import sys

import numpy as np
from PIL import Image

args = [a for a in sys.argv[1:] if not a.startswith('--')]
if len(args) < 3:
    sys.exit(__doc__)
atlas, saida, cols = args[0], args[1], int(args[2])
linhas = int(args[3]) if len(args) > 3 else cols
img = Image.open(atlas).convert('RGBA')
w, h = img.size
assert w % cols == 0 and h % linhas == 0, f'{w}x{h} nao divide em {cols}x{linhas}'
qw, qh = w // cols, h // linhas
os.makedirs(saida, exist_ok=True)
for velho in os.listdir(saida):  # restos de um corte anterior trocariam a ordem
    if velho.startswith('quadro_') and velho.endswith('.png'):
        os.remove(os.path.join(saida, velho))
qs = [img.crop((c * qw, r * qh, (c + 1) * qw, (r + 1) * qh))
      for r, c in (divmod(k, cols) for k in range(cols * linhas))]
if '--pular-vazios' in sys.argv:
    while qs and np.array(qs[-1])[..., 3].max() == 0:
        qs.pop()
for i, q in enumerate(qs, 1):
    q.save(os.path.join(saida, f'quadro_{i:03d}.png'), optimize=True)
print(len(qs), 'quadros de', qw, 'x', qh)
