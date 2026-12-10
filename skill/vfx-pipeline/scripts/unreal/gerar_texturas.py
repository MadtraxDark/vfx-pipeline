# Gera texturas de VFX com um material procedural (M_GeradorVFX) e exporta PNG
import unreal

# ajuste por projeto
PASTA = '/Game/VFXPipeline/Texturas'
NOME = 'M_GeradorVFX'
PREFIXO = 'vfx_'
SAIDA = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + 'VFXExport/texturas'

HLSL = r'''
struct FR
{
    float h(float2 p) { p = frac(p * float2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return frac((p.x + p.y) * p.x); }
    float2 h2(float2 p) { return float2(h(p), h(p + 19.19)); }
    float vn(float2 uv, float per)
    {
        float2 p = uv * per; float2 i = floor(p); float2 f = frac(p); f = f * f * (3 - 2 * f);
        float2 a = fmod(i + per, per); float2 b = fmod(i + 1 + per, per);
        return lerp(lerp(h(a), h(float2(b.x, a.y)), f.x), lerp(h(float2(a.x, b.y)), h(b), f.x), f.y);
    }
    float fbm(float2 uv, float per)
    {
        return vn(uv, per) * 0.5333 + vn(uv + 0.37, per * 2) * 0.2667 + vn(uv + 0.71, per * 4) * 0.1333 + vn(uv + 0.13, per * 8) * 0.0667;
    }
    float cel(float2 uv, float per)
    {
        float2 p = uv * per; float2 i = floor(p); float2 f = frac(p); float d1 = 8, d2 = 8;
        for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++)
        {
            float2 g = float2(x, y); float2 o = h2(fmod(i + g + per, per));
            float d = length(g + o - f);
            if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) { d2 = d; }
        }
        return d2 - d1;
    }
};
FR n;
int m = (int)round(Mode);
float2 uv = UV;
float2 c = uv * 2 - 1;
float r = length(c);
float a = atan2(c.y, c.x) / 6.2831853 + 0.5;

if (m == 0)   // DETALHE: veios incandescentes tileaveis
{
    float2 w = uv + 0.30 * float2(n.fbm(uv + 0.2, 3), n.fbm(uv + 0.6, 3));
    float crista = pow(saturate(1 - abs(n.fbm(w, 4) * 2 - 1)), 5);
    float fina = pow(saturate(1 - abs(n.fbm(w + 0.5, 7) * 2 - 1)), 9);
    float massa = saturate((n.fbm(uv + 0.8, 3) - 0.35) * 2.2);
    float v = saturate(crista * 0.8 + fina * 0.6 + massa * 0.45);
    float3 cor = lerp(float3(0.82, 0.27, 0.03), float3(1.0, 0.66, 0.14), saturate(v * 2));
    return lerp(cor, float3(1.0, 0.98, 0.88), saturate(v * 2 - 1));
}
if (m == 1)   // WARP: vetores em R e G, 0.5 = parado
{
    float x = (n.fbm(uv, 4) - 0.5) * 2.4;
    float y = (n.fbm(uv + float2(0.43, 0.17), 4) - 0.5) * 2.4;
    return float3(saturate(0.5 + x * 0.5), saturate(0.5 + y * 0.5), 1);
}
if (m == 2)   // CLARAO: estrela irregular (alpha)
{
    float longos = pow(saturate(n.vn(float2(a, 0.5), 11)), 2) * 0.55;
    float curtos = pow(saturate(n.vn(float2(a, 0.25), 31)), 3) * 0.40;
    float alcance = 0.30 + longos + curtos;
    float corpo = pow(saturate(1 - r / alcance), 1.15);
    float nucleo = pow(saturate(1 - r / 0.34), 1.5);
    float g = 0.72 + 0.56 * n.fbm(uv, 6);
    float v = saturate(max(corpo * g * 1.25, nucleo * 1.4)) * saturate((0.98 - r) * 8);
    return v.xxx;
}
if (m == 3)   // ANEL de choque quebrado (alpha)
{
    float q = n.fbm(float2(a, r * 0.35), 9);
    float centro = 0.70 + (q - 0.5) * 0.14;
    float d = r - centro;
    float perfil = d > 0 ? saturate(1 - d / 0.07) : saturate(1 + d / 0.24);
    float v = pow(perfil, 1.4) * saturate(0.25 + 1.5 * n.fbm(float2(a, r * 0.8), 7)) * saturate((0.98 - r) * 8);
    return saturate(v).xxx;
}
// m == 4  BRASA: nuvem granulada para dissolver (alpha)
float f = n.fbm(uv, 5);
float borda = saturate(1 - r / (0.62 + (f - 0.5) * 0.7));
float grao = n.fbm(uv + 0.31, 9);
float v4 = saturate(pow(borda, 0.8) * (0.35 + 1.5 * grao * f * 1.7)) * saturate((0.96 - r) * 6);
return v4.xxx;
'''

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
    cust.set_editor_property('code', HLSL)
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
