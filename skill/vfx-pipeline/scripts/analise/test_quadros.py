"""Teste do quadros.py com video sintetico: tela preta com um clarao branco em t=1 s.
Uso: python test_quadros.py"""
import os
import subprocess
import sys
import tempfile

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import quadros  # noqa: E402

with tempfile.TemporaryDirectory() as tmp:
    v = os.path.join(tmp, 'v.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=black:s=128x96:r=30:d=2',
                    '-vf', "drawbox=w=128:h=96:c=white:t=fill:enable='between(t,1,1.1)'",
                    '-pix_fmt', 'yuv420p', v], check=True)
    vi = quadros.info(v)
    assert (vi['largura'], vi['altura'], round(vi['fps'])) == (128, 96, 30)
    picos = quadros.energia(v, os.path.join(tmp, 'e.png'))
    # liga em 1,0 s e desliga em 1,1 s: qualquer um dos dois flancos vale
    assert any(0.95 <= p / 30 <= 1.25 for p in picos), f'pico do clarao fora de 1 s: {picos}'
    n = quadros.folha(v, os.path.join(tmp, 'f.png'), 0.9, 1.2, recorte=[0, 0, 64, 48], largura=64)
    assert 8 <= n <= 10, n
    assert Image.open(os.path.join(tmp, 'f.png')).width == 6 * (64 + 4)
print('ok')
