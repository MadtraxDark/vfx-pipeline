# Gera texturas de VFX com um material procedural (M_GeradorVFX) e exporta PNG
import os

import unreal

# ajuste por projeto
PASTA = '/Game/VFXPipeline/Texturas'
NOME = 'M_GeradorVFX'
PREFIXO = 'vfx_'
SAIDA = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + 'VFXExport/texturas'

HLSL = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vfx_pipeline', 'gerador.hlsl')

def material():
    caminho = PASTA + '/' + NOME
    lib = unreal.MaterialEditingLibrary
    if unreal.EditorAssetLibrary.does_asset_exist(caminho):
        mat = unreal.load_asset(caminho)
        lib.delete_all_material_expressions(mat)
    else:
        mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(NOME, PASTA, unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    uv = lib.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, -600, 0)
    modo = lib.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -600, 150)
    modo.set_editor_property('parameter_name', 'Mode')
    cust = lib.create_material_expression(mat, unreal.MaterialExpressionCustom, -300, 0)
    entradas = []
    for nome in ('UV', 'Mode'):
        ci = unreal.CustomInput()
        ci.set_editor_property('input_name', nome)
        entradas.append(ci)
    cust.set_editor_property('inputs', entradas)
    cust.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    with open(HLSL, encoding='utf-8') as f:
        cust.set_editor_property('code', f.read())
    lib.connect_material_expressions(uv, '', cust, 'UV')
    lib.connect_material_expressions(modo, '', cust, 'Mode')
    lib.connect_material_property(cust, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.recompile_material(mat)
    unreal.EditorAssetLibrary.save_asset(caminho)
    return mat

mat = material()
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for modo, nome, tam in ((0, 'detalhe', 256), (1, 'warp', 128), (2, 'clarao', 512), (3, 'anel', 256), (4, 'brasa', 256)):
    rt = unreal.RenderingLibrary.create_render_target2d(mundo, tam, tam, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    mid = unreal.MaterialLibrary.create_dynamic_material_instance(mundo, mat)
    mid.set_scalar_parameter_value('Mode', modo)
    unreal.RenderingLibrary.clear_render_target2d(mundo, rt)
    unreal.RenderingLibrary.draw_material_to_render_target(mundo, rt, mid)
    unreal.RenderingLibrary.export_render_target(mundo, rt, SAIDA, PREFIXO + nome + '.png')
    unreal.log('VFX_TEXGEN ' + nome)
unreal.log('VFX_TEXGEN fim')
