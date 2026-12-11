"""Toolset do pipeline de VFX. Registre chamando registrar() no init_unreal.py do projeto."""
import unreal

from toolset_registry.registration import Registration

from vfx_pipeline import tests
from vfx_pipeline.toolset import VFXPipelineTools

_registro = Registration([VFXPipelineTools])


def registrar() -> None:
    _registro.register()
    tests._test_runner = unreal.PythonTestRunner.create(
        'AI.Toolsets.VFXPipeline',
        unreal.PythonTestRunnerSearchOptions(root_module=tests.__name__))
