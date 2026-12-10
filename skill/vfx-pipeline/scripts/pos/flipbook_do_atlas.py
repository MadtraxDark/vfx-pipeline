"""Atlas EXR 4x4 (quadros de 512) do Niagara Baker -> flipbook PNG 1024 para o Roblox.
Descarta o quadro 0 do atlas, entao o 16o quadro do flipbook sai vazio (transparente).
Requer OpenEXR >= 3.3 (API OpenEXR.File); veja requirements.txt.
Uso: python flipbook_do_atlas.py atlas.exr saida.png"""
import sys
import numpy as np
import OpenEXR
from PIL import Image
from scipy.ndimage import gaussian_filter

with OpenEXR.File(sys.argv[1]) as f:
    ch = f.channels()
    a = np.array((ch['RGBA'] if 'RGBA' in ch else ch['RGB']).pixels, dtype=np.float32)[..., :3]

F, C = 512, 256
out = np.zeros((1024, 1024, 4), np.float32)
for k in range(15):
    r, c = divmod(k + 1, 4)  # descarta o quadro 0 (sem impacto)
    q = np.nan_to_num(a[r * F:(r + 1) * F, c * F:(c + 1) * F][128:384, 128:384])
    q = np.clip(q, 0, 40)
    glow = 0.30 * gaussian_filter(q, (2.5, 2.5, 0)) + 0.35 * gaussian_filter(q, (9, 9, 0))
    x = 1 - np.exp(-(q + glow) * 0.24)
    yy, xx = np.mgrid[0:C, 0:C]
    borda = np.clip(np.minimum.reduce([xx, yy, C - 1 - xx, C - 1 - yy]) / 16.0, 0, 1)[..., None]
    x *= borda  # um quadro nao sangra no vizinho
    al = x.max(axis=2, keepdims=True)
    rgb = np.where(al > 1e-4, x / np.maximum(al, 1e-4), 0)
    rr, cc = divmod(k, 4)
    out[rr * C:(rr + 1) * C, cc * C:(cc + 1) * C] = np.concatenate([rgb, al], axis=2)
Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(sys.argv[2], optimize=True)
