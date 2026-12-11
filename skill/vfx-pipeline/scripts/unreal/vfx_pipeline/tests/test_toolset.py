"""Testes do VFXPipelineTools. Rodam pelo AutomationTestToolset (filtro AI.Toolsets.VFXPipeline)."""
import os
import struct
import tempfile

import unreal

from toolset_registry.tests.toolset_testcase import ToolCallTestCase
from toolset_registry.tests.automation import create_temp_folder
from editor_toolset.toolsets.texture import TextureTools
from vfx_pipeline.toolset import TEXTURAS, VFXPipelineTools, pasta_export

PREFIXO = 'vfxteste_'


def _lado_png(caminho: str) -> tuple[int, int]:
    with open(caminho, 'rb') as f:
        cabecalho = f.read(24)
    assert cabecalho[:8] == b'\x89PNG\r\n\x1a\n', 'nao e PNG: ' + caminho
    return struct.unpack('>II', cabecalho[16:24])


def _tga(pasta: str) -> str:
    caminho = os.path.join(pasta, 'tex.tga')
    with open(caminho, 'wb') as f:
        f.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, 4, 4, 24, 0))
        f.write(b'\x00\x80\xff' * 16)
    return caminho


class VFXPipelineToolsTestCase(ToolCallTestCase):
    """Testa VFXPipelineTools."""

    def test_generate_textures(self):
        """Grava os cinco PNGs com o tamanho de cada textura."""
        with create_temp_folder() as pasta:
            caminhos = VFXPipelineTools.generate_textures(pasta, PREFIXO)
        try:
            self.assertEqual(len(caminhos), len(TEXTURAS))
            for caminho, (nome, _modo, lado) in zip(caminhos, TEXTURAS):
                self.assertTrue(caminho.endswith(PREFIXO + nome + '.png'))
                self.assertEqual(_lado_png(caminho), (lado, lado))
        finally:
            for caminho in caminhos:
                os.remove(caminho)

    def test_export_texture(self):
        """Exporta uma textura importada e devolve o arquivo gravado."""
        with create_temp_folder() as pasta, tempfile.TemporaryDirectory() as tmp:
            textura = TextureTools.import_file(pasta, 'Tex', _tga(tmp))[0]
            caminho = VFXPipelineTools.export_texture(textura, PREFIXO + 'export')
            try:
                self.assertTrue(os.path.getsize(caminho) > 0)
            finally:
                os.remove(caminho)

    def test_serve_files(self):
        """Devolve a URL de cada PNG com o prefixo e para sem erro."""
        arquivo = os.path.join(pasta_export('final'), PREFIXO + 'a.png')
        with open(arquivo, 'wb') as f:
            f.write(b'\x89PNG\r\n\x1a\n')
        try:
            urls = VFXPipelineTools.serve_files(PREFIXO, 5.0)
            self.assertEqual(urls, ['http://127.0.0.1:8765/' + PREFIXO + 'a.png'])
        finally:
            VFXPipelineTools.stop_serving()
            os.remove(arquivo)

    def test_serve_files_sem_arquivos(self):
        """Falha quando nenhum PNG tem o prefixo."""
        with self.assertToolRaisesRuntimeError():
            VFXPipelineTools.serve_files('prefixo_que_nao_existe_', 5.0)

    def test_serve_files_duas_vezes(self):
        """Falha ao iniciar um segundo servidor sem parar o primeiro."""
        arquivo = os.path.join(pasta_export('final'), PREFIXO + 'b.png')
        with open(arquivo, 'wb') as f:
            f.write(b'\x89PNG\r\n\x1a\n')
        try:
            VFXPipelineTools.serve_files(PREFIXO, 5.0)
            with self.assertToolRaisesRuntimeError():
                VFXPipelineTools.serve_files(PREFIXO, 5.0)
        finally:
            VFXPipelineTools.stop_serving()
            os.remove(arquivo)

    def test_stop_serving_sem_servidor(self):
        """Não faz nada quando não há servidor."""
        VFXPipelineTools.stop_serving()
