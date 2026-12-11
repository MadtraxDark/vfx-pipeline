"""Malhas de efeito com UV para rolar textura, e flipbook de malha animada. Blender 4.2+.
Tudo fica na colecao COL_VFX; o resto da cena nao e tocado.

Pelo MCP (execute_blender_code):
    ns = {}; exec(open('.../malhas_vfx.py', encoding='utf-8').read(), ns)
    result = ns['gerar']('C:/saida')            # FBX + JSON de cada malha
    result = ns['flipbook_anel']('C:/saida/atlas.exr')
Pelo terminal: blender --background --python malhas_vfx.py -- C:/saida
"""
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

COLECAO = 'COL_VFX'
ORCAMENTO = 512  # triangulos por malha; efeito no Roblox fica bem abaixo disso
TAU = 2 * math.pi


def _lerp(a, b, t):
    return a + (b - a) * t


# Cada forma e uma grade (u, v) em 0..1 -> posicao. A UV da malha e a propria (u, v):
# U em volta ou ao longo, V de dentro para fora. Laco fechado repete a coluna da emenda.
# fora(p) da a direcao esperada da normal no ponto p.
FORMAS = {
    'anel': dict(  # onda de choque plana, no plano XY
        colunas=48, linhas=1,
        ponto=lambda u, v: (_lerp(0.6, 1.0, v) * math.cos(TAU * u),
                            _lerp(0.6, 1.0, v) * math.sin(TAU * u), 0),
        fora=lambda p: Vector((0, 0, 1))),
    'corte': dict(  # arco de 150 graus que afina nas pontas, no plano XY
        colunas=24, linhas=1,
        ponto=lambda u, v: (lambda a, w: ((1 - w / 2 + w * v) * math.cos(a),
                                          (1 - w / 2 + w * v) * math.sin(a), 0))(
            math.radians(_lerp(-75, 75, u)), 0.35 * math.sin(math.pi * _lerp(0.04, 0.96, u))),
        fora=lambda p: Vector((0, 0, 1))),
    'cone': dict(  # feixe ou tornado: aberto, sem tampa, ponta em Z=0
        colunas=32, linhas=4,
        ponto=lambda u, v: (_lerp(0.08, 1.0, v) * math.cos(TAU * u),
                            _lerp(0.08, 1.0, v) * math.sin(TAU * u), 2.0 * v),
        fora=lambda p: Vector((p.x, p.y, 0))),
    'cupula': dict(  # escudo ou explosao: meia esfera aberta, borda em Z=0
        colunas=32, linhas=4,
        ponto=lambda u, v: (lambda f: (math.sin(f) * math.cos(TAU * u),
                                       math.sin(f) * math.sin(TAU * u), math.cos(f)))(
            _lerp(0.06, math.pi / 2, v)),
        fora=lambda p: Vector(p)),
}


def _colecao():
    col = bpy.data.collections.get(COLECAO)
    if col is None:
        col = bpy.data.collections.new(COLECAO)
        bpy.context.scene.collection.children.link(col)
    return col


def criar(nome, duas_faces=None):
    """Cria (ou recria) a malha VFX_<nome> em COL_VFX e confere a geometria.
    duas_faces: copia as faces viradas. O Roblox nao desenha o verso (testado), entao o
    padrao e ligado nas formas planas, vistas dos dois lados."""
    if duas_faces is None:
        duas_faces = nome in ('anel', 'corte')
    f = FORMAS[nome]
    nc, nl = f['colunas'], f['linhas']
    bm = bmesh.new()
    vs = [[bm.verts.new(f['ponto'](i / nc, j / nl)) for j in range(nl + 1)] for i in range(nc + 1)]
    uv = bm.loops.layers.uv.new('UVMap')
    for i in range(nc):
        for j in range(nl):
            face = bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
            for loop, (a, b) in zip(face.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                loop[uv].uv = (a / nc, b / nl)
    bm.normal_update()
    if sum(fc.normal.dot(f['fora'](fc.calc_center_median())) for fc in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        bm.normal_update()
    bmesh.ops.triangulate(bm, faces=bm.faces[:])  # o Roblox triangula de qualquer jeito

    tris = len(bm.faces)
    assert tris <= ORCAMENTO, f'{nome}: {tris} triangulos'
    assert all(fc.calc_area() > 1e-6 for fc in bm.faces), f'{nome}: triangulo degenerado'
    assert all(fc.normal.dot(f['fora'](fc.calc_center_median())) > 0 for fc in bm.faces), \
        f'{nome}: normal virada para dentro'
    assert all(0 <= c <= 1 for fc in bm.faces for lp in fc.loops for c in lp[uv].uv), \
        f'{nome}: UV fora de 0..1'
    assert not any(v.is_wire or not v.link_faces for v in bm.verts), f'{nome}: vertice solto'
    if duas_faces:  # vertices proprios no verso, para a normal de cada lado ficar certa
        copia = bmesh.ops.duplicate(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:])['geom']
        bmesh.ops.reverse_faces(bm, faces=[g for g in copia if isinstance(g, bmesh.types.BMFace)])
        assert len(bm.faces) <= ORCAMENTO, f'{nome}: {len(bm.faces)} triangulos'

    malha = bpy.data.meshes.get('VFX_' + nome) or bpy.data.meshes.new('VFX_' + nome)
    bm.to_mesh(malha)
    bm.free()
    obj = bpy.data.objects.get('VFX_' + nome) or bpy.data.objects.new('VFX_' + nome, malha)
    if obj.name not in _colecao().objects:
        _colecao().objects.link(obj)
    return obj


def _medidas(obj):
    m = obj.data
    return {'triangulos': len(m.polygons), 'vertices': len(m.vertices),
            'tamanho_m': [round(c, 3) for c in obj.dimensions]}


def exportar(obj, pasta):
    """FBX para o Roblox/Unreal e JSON (vertices, uv, triangulos) para EditableMesh."""
    fbx = os.path.join(pasta, obj.name + '.fbx')
    for o in bpy.context.view_layer.objects:
        o.select_set(o == obj)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, object_types={'MESH'},
                             mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False,
                             axis_forward='-Z', axis_up='Y')
    m = obj.data
    uvs = [None] * len(m.vertices)
    for lp in m.loops:  # cada vertice tem uma UV so, porque a emenda e duplicada
        uvs[lp.vertex_index] = [round(c, 5) for c in m.uv_layers.active.data[lp.index].uv]
    dados = {'vertices': [[round(c, 5) for c in v.co] for v in m.vertices], 'uv': uvs,
             'triangulos': [list(p.vertices) for p in m.polygons]}
    with open(os.path.join(pasta, obj.name + '.json'), 'w', encoding='utf-8') as f:
        json.dump(dados, f)
    return fbx


def gerar(pasta, nomes=None):
    """Cria e exporta as malhas. Devolve as medidas de cada uma."""
    os.makedirs(pasta, exist_ok=True)
    camada = bpy.context.view_layer
    selecao, ativo = list(bpy.context.selected_objects), camada.objects.active
    saida = {}
    try:
        for nome in nomes or FORMAS:
            obj = criar(nome)
            saida[nome] = dict(_medidas(obj), fbx=exportar(obj, pasta))
    finally:  # o export mexe na selecao; devolve a do usuario
        for o in camada.objects:
            o.select_set(o in selecao)
        camada.objects.active = ativo
    return saida


def flipbook_anel(saida_exr, textura=None, quadros=16, lado=512):
    """Renderiza o anel abrindo e sumindo e monta o atlas 4x4 em EXR, no formato do Niagara
    Baker: quadro 0 vazio, efeito dentro da metade central de cada quadro (o
    flipbook_do_atlas.py corta so essa parte). textura: PNG opcional que substitui a cor,
    pela UV (U em volta, V para fora), por exemplo VFX_detalhe.png."""
    assert 2 <= quadros <= 16, 'o atlas tem 4x4 quadros'
    cena = bpy.context.scene
    anel = criar('anel')
    mat = bpy.data.materials.get('VFX_emissao') or bpy.data.materials.new('VFX_emissao')
    mat.use_nodes = True
    nos = mat.node_tree.nodes
    nos.clear()
    em = nos.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (1.0, 0.45, 0.12, 1)
    mat.node_tree.links.new(em.outputs[0], nos.new('ShaderNodeOutputMaterial').inputs[0])
    if textura:
        tex = nos.new('ShaderNodeTexImage')
        tex.image = bpy.data.images.load(textura, check_existing=True)
        mat.node_tree.links.new(tex.outputs['Color'], em.inputs['Color'])
    anel.data.materials.clear()
    anel.data.materials.append(mat)

    cam_dados = bpy.data.cameras.get('VFX_camera') or bpy.data.cameras.new('VFX_camera')
    cam_dados.type, cam_dados.ortho_scale = 'ORTHO', 4.4  # anel cheio (raio 1) cabe na metade central
    cam = bpy.data.objects.get('VFX_camera') or bpy.data.objects.new('VFX_camera', cam_dados)
    if cam.name not in _colecao().objects:
        _colecao().objects.link(cam)
    cam.location, cam.rotation_euler = (0, 0, 5), (0, 0, 0)

    antes = dict(camera=cena.camera, mundo=cena.world, x=cena.render.resolution_x,
                 y=cena.render.resolution_y, pct=cena.render.resolution_percentage,
                 vista=cena.view_settings.view_transform, look=cena.view_settings.look,
                 filme=cena.render.film_transparent, arquivo=cena.render.filepath,
                 formato=cena.render.image_settings.file_format)
    img = os.path.join(os.path.dirname(saida_exr), '_quadro.exr')
    escuro = bpy.data.worlds.get('VFX_escuro') or bpy.data.worlds.new('VFX_escuro')
    escuro.use_nodes = True  # mundo novo vem cinza (0,05), o que vira alfa no flipbook
    escuro.node_tree.nodes['Background'].inputs['Strength'].default_value = 0
    # so o anel aparece: os outros objetos visiveis da cena saem da renderizacao
    ocultos = [o for o in cena.objects if o != anel and not o.hide_render]
    try:
        for o in ocultos:
            o.hide_render = True
        cena.camera, cena.world = cam, escuro
        cena.render.resolution_x = cena.render.resolution_y = lado
        cena.render.resolution_percentage = 100
        cena.render.film_transparent = False
        cena.view_settings.view_transform, cena.view_settings.look = 'Standard', 'None'
        atlas = np.zeros((lado * 4, lado * 4, 3), np.float32)
        cena.render.image_settings.file_format = 'OPEN_EXR'
        for k in range(1, quadros):  # quadro 0 fica preto, como no Baker
            t = k / quadros  # o ultimo quadro ainda aparece; o 16o do flipbook ja sai vazio
            anel.scale = (_lerp(0.25, 1.0, 1 - (1 - t) ** 3),) * 3
            em.inputs['Strength'].default_value = 12 * (1 - t) ** 1.5
            cena.render.filepath = img
            bpy.ops.render.render(write_still=True)
            im = bpy.data.images.load(img, check_existing=False)
            px = np.array(im.pixels[:], np.float32).reshape(lado, lado, 4)[::-1, :, :3]
            bpy.data.images.remove(im)
            r, c = divmod(k, 4)
            atlas[r * lado:(r + 1) * lado, c * lado:(c + 1) * lado] = px
    finally:
        if os.path.exists(img):
            os.remove(img)
        cena.render.filepath = antes['arquivo']
        cena.render.image_settings.file_format = antes['formato']
        for o in ocultos:
            o.hide_render = False
        cena.camera, cena.world = antes['camera'], antes['mundo']
        cena.render.resolution_x, cena.render.resolution_y = antes['x'], antes['y']
        cena.render.resolution_percentage = antes['pct']
        cena.view_settings.view_transform, cena.view_settings.look = antes['vista'], antes['look']
        cena.render.film_transparent = antes['filme']
        anel.scale = (1, 1, 1)

    out = bpy.data.images.new('VFX_atlas', lado * 4, lado * 4, float_buffer=True, alpha=False)
    rgba = np.concatenate([atlas[::-1], np.ones((lado * 4, lado * 4, 1), np.float32)], axis=2)
    out.pixels.foreach_set(rgba.ravel())
    out.filepath_raw, out.file_format = saida_exr, 'OPEN_EXR'
    out.save()
    bpy.data.images.remove(out)
    return {'atlas': saida_exr, 'pico': round(float(atlas.max()), 2)}


if __name__ == '__main__' and '--' in sys.argv:
    print(json.dumps(gerar(sys.argv[sys.argv.index('--') + 1]), indent=1))
