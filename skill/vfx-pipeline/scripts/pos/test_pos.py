"""Teste do pos-processamento com entradas sinteticas. Uso: python test_pos.py"""
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
import OpenEXR
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))


def rodar(script, *args):
    return subprocess.run([sys.executable, os.path.join(AQUI, script), *args],
                          check=True, capture_output=True, text=True)


with tempfile.TemporaryDirectory() as tmp:
    # flipbook: cada quadro 512 do atlas tem um quadrado claro no centro
    atlas = np.zeros((2048, 2048, 3), np.float32)
    for k in range(16):
        r, c = divmod(k, 4)
        atlas[r * 512 + 200:r * 512 + 312, c * 512 + 200:c * 512 + 312] = (8, 4, 1)
    exr, saida = os.path.join(tmp, 'a.exr'), os.path.join(tmp, 'f.png')
    OpenEXR.File({'compression': OpenEXR.ZIP_COMPRESSION, 'type': OpenEXR.scanlineimage},
                 {'RGB': atlas}).write(exr)
    rodar('flipbook_do_atlas.py', exr, saida)
    f = np.array(Image.open(saida))
    assert f.shape == (1024, 1024, 4)
    assert f[128, 128, 3] > 200, 'centro do quadro 1 deveria ser opaco'
    assert f[0, :, 3].max() == 0, 'borda do quadro deveria ser transparente'
    assert f[768:, 768:, 3].max() == 0, '16o quadro deveria ser vazio'

    # cortar: o flipbook acima tem 15 quadros cheios e 1 vazio
    qs = os.path.join(tmp, 'quadros')
    rodar('cortar_atlas.py', saida, qs, '4', '--pular-vazios')
    assert sorted(os.listdir(qs)) == [f'quadro_{i:03d}.png' for i in range(1, 16)]
    assert Image.open(os.path.join(qs, 'quadro_001.png')).size == (256, 256)

    # alfa: nomes de saida precisam bater com o prefixo que o servidor da Unreal procura
    ent, sai = os.path.join(tmp, 'ent'), os.path.join(tmp, 'sai')
    os.mkdir(ent)
    nomes = ['detalhe', 'warp', 'clarao', 'anel', 'brasa']
    for n in nomes:
        cor = (188, 188, 255, 0) if n == 'warp' else (255, 255, 255, 0)
        Image.new('RGBA', (64, 64), cor).save(os.path.join(ent, f'vfx_{n}.png'))
    r = rodar('montar_alfa.py', ent, sai)
    assert 'AVISO' in r.stderr, 'warp com gamma errado deveria avisar'
    with open(os.path.join(AQUI, '..', 'unreal', 'servir_texturas.py'), encoding='utf-8') as s:
        prefixo = re.search(r"PREFIXO = '(\w+)'", s.read()).group(1)
    assert sorted(os.listdir(sai)) == sorted(f'{prefixo}{n}.png' for n in nomes)
    anel = np.array(Image.open(os.path.join(sai, f'{prefixo}anel.png')))
    assert anel[32, 32, 3] == 255 and anel[0, 0, 3] == 0

    # warp fora de 128 sai recentrado; brasa sai sem ganho, para o alfa continuar em degrade
    Image.new('RGBA', (64, 64), (140, 115, 255, 0)).save(os.path.join(ent, 'vfx_warp.png'))
    Image.new('RGBA', (64, 64), (128, 128, 128, 0)).save(os.path.join(ent, 'vfx_brasa.png'))
    rodar('montar_alfa.py', ent, sai)
    warp = np.array(Image.open(os.path.join(sai, f'{prefixo}warp.png')))
    assert all(127 <= warp[..., i].mean() <= 128 for i in (0, 1))
    assert np.array(Image.open(os.path.join(sai, f'{prefixo}brasa.png')))[32, 32, 3] == 128

print('ok')
