"""Toolset VFXPipelineTools: texturas procedurais, export e servidor local para o Roblox Studio."""
import http.server
import os
import time

import unreal

import toolset_registry

PORTA = 8765
_HLSL = r'''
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
# (nome, Mode do material, lado em pixels)
TEXTURAS = (('detalhe', 0, 256), ('warp', 1, 128), ('clarao', 2, 512), ('anel', 3, 256), ('brasa', 4, 256))

_servidor: dict = {}


def pasta_export(sub: str) -> str:
    """Caminho absoluto de Saved/VFXExport/<sub>/, criado se faltar."""
    base = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())
    caminho = os.path.join(base, 'VFXExport', sub)
    os.makedirs(caminho, exist_ok=True)
    return caminho


@unreal.uclass()
class VFXPipelineTools(unreal.ToolsetDefinition):
    """Pipeline de VFX da Unreal para o Roblox: gera texturas procedurais de partícula,
    exporta texturas para disco e serve os PNGs finais em localhost para o upload no Roblox Studio."""

    @toolset_registry.tool_call
    @staticmethod
    def generate_textures(material_folder: str = '/Game/VFXPipeline', prefix: str = 'vfx_') -> list[str]:
        """Desenha as cinco texturas procedurais (detalhe, warp, clarao, anel, brasa) e grava PNG
        em Saved/VFXExport/texturas. Recria o material M_GeradorVFX em material_folder.
        O alfa sai vazio: monte-o com montar_alfa.py.

        Args:
            material_folder: Pasta do Content Browser para o material gerador.
            prefix: Prefixo dos arquivos.

        Returns:
            Caminhos absolutos dos PNGs gravados.
        """
        if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
            raise RuntimeError('Pare o Play in Editor antes de gerar texturas.')
        mat = VFXPipelineTools._material(material_folder.rstrip('/'))
        mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        saida = pasta_export('texturas')
        gravados = []
        for nome, modo, lado in TEXTURAS:
            rt = unreal.RenderingLibrary.create_render_target2d(mundo, lado, lado, unreal.TextureRenderTargetFormat.RTF_RGBA8)
            mid = unreal.MaterialLibrary.create_dynamic_material_instance(mundo, mat)
            mid.set_scalar_parameter_value('Mode', modo)
            unreal.RenderingLibrary.clear_render_target2d(mundo, rt)
            unreal.RenderingLibrary.draw_material_to_render_target(mundo, rt, mid)
            arquivo = prefix + nome + '.png'
            unreal.RenderingLibrary.export_render_target(mundo, rt, saida, arquivo)
            caminho = os.path.join(saida, arquivo)
            if not os.path.isfile(caminho):
                raise RuntimeError('Export do render target falhou: ' + caminho)
            gravados.append(caminho)
        return gravados

    @toolset_registry.tool_call
    @staticmethod
    def export_texture(texture: unreal.Texture2D, file_name: str) -> str:
        """Exporta uma textura (por exemplo, o atlas do Niagara Baker) para Saved/VFXExport,
        tentando PNG, EXR, TGA e HDR nessa ordem.

        Args:
            texture: Textura a exportar.
            file_name: Nome do arquivo, sem extensão.

        Returns:
            Caminho absoluto do arquivo gravado.
        """
        base = os.path.join(pasta_export(''), file_name)
        erros = []
        for ext in ('png', 'exr', 'tga', 'hdr'):
            t = unreal.AssetExportTask()
            t.object = texture
            t.filename = base + '.' + ext
            t.automated = True
            t.prompt = False
            t.replace_identical = True
            if unreal.Exporter.run_asset_export_task(t) and os.path.isfile(t.filename):
                return t.filename
            erros += list(t.errors)
        raise RuntimeError('Nenhum formato exportou %s: %s' % (texture.get_path_name(), erros))

    @toolset_registry.tool_call
    @staticmethod
    def serve_files(prefix: str = 'VFX_', seconds: float = 180.0) -> list[str]:
        """Serve os PNGs de Saved/VFXExport/final que começam com prefix em
        http://127.0.0.1:8765, para o upload_image do Roblox Studio. Para sozinho após seconds.

        Args:
            prefix: Prefixo dos arquivos servidos.
            seconds: Tempo até o servidor parar.

        Returns:
            URLs servidas.
        """
        if _servidor:
            raise RuntimeError('Já existe um servidor ativo; chame stop_serving antes.')
        pasta = pasta_export('final')
        dados = {}
        for nome in os.listdir(pasta):
            if nome.startswith(prefix) and nome.endswith('.png'):
                with open(os.path.join(pasta, nome), 'rb') as f:
                    dados['/' + nome] = f.read()
        if not dados:
            raise RuntimeError('Nenhum %s*.png em %s' % (prefix, pasta))

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                d = dados.get(self.path)
                if d is None:
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header('Content-Type', 'image/png')
                self.send_header('Content-Length', str(len(d)))
                self.end_headers()
                self.wfile.write(d)

            def log_message(self, *a):
                pass

        srv = http.server.HTTPServer(('127.0.0.1', PORTA), Handler)
        srv.timeout = 0
        fim = time.time() + seconds

        def tick(_dt):
            srv.handle_request()
            if time.time() > fim:
                VFXPipelineTools.stop_serving()

        _servidor['srv'] = srv
        _servidor['tick'] = unreal.register_slate_post_tick_callback(tick)
        return ['http://127.0.0.1:%d%s' % (PORTA, caminho) for caminho in sorted(dados)]

    @toolset_registry.tool_call
    @staticmethod
    def stop_serving() -> None:
        """Para o servidor de serve_files. Não faz nada se ele não estiver ativo."""
        if not _servidor:
            return
        unreal.unregister_slate_post_tick_callback(_servidor.pop('tick'))
        _servidor.pop('srv').server_close()

    @staticmethod
    def _material(pasta: str) -> unreal.Material:
        caminho = pasta + '/M_GeradorVFX'
        lib = unreal.MaterialEditingLibrary
        if unreal.EditorAssetLibrary.does_asset_exist(caminho):
            mat = unreal.load_asset(caminho)
            lib.delete_all_material_expressions(mat)
        else:
            mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
                'M_GeradorVFX', pasta, unreal.Material, unreal.MaterialFactoryNew())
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
        cust.set_editor_property('code', _HLSL)
        lib.connect_material_expressions(uv, '', cust, 'UV')
        lib.connect_material_expressions(modo, '', cust, 'Mode')
        lib.connect_material_property(cust, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        lib.recompile_material(mat)
        unreal.EditorAssetLibrary.save_asset(caminho)
        return mat
