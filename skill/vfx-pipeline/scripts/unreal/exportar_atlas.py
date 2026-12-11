# Exporta o atlas do flipbook (PNG se possivel, senao EXR). Ajuste ATLAS e SAIDA por efeito.
import unreal
ATLAS = '/Game/VFXPipeline/NS_Efeito_BakedAtlas_Texture2D_0'
SAIDA = 'VFXExport/atlas'
saved = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())
tex = unreal.load_asset(ATLAS)
if tex is None:
    raise RuntimeError('VFX_EXPORT atlas nao encontrado: ' + ATLAS)
unreal.log('VFX_TEX %s %sx%s comp=%s src=%s' % (tex, tex.blueprint_get_size_x(), tex.blueprint_get_size_y(), tex.get_editor_property('compression_settings'), tex.get_editor_property('srgb')))
for ext in ('png', 'exr', 'tga', 'hdr'):
    t = unreal.AssetExportTask()
    t.object = tex
    t.filename = saved + SAIDA + '.' + ext
    t.automated = True
    t.prompt = False
    t.replace_identical = True
    ok = unreal.Exporter.run_asset_export_task(t)
    unreal.log('VFX_EXPORT %s %s %s' % (ext, ok, list(t.errors)))
    if ok:
        break
else:
    raise RuntimeError('VFX_EXPORT nenhum formato exportou ' + ATLAS)
