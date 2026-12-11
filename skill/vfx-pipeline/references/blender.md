# Blender (malhas de efeito e flipbook de malha)

Testado no Blender 5.3.1 com o MCP oficial (add-on ligado, ferramenta
`execute_blender_code`) e no Studio 0.750.

## Quando usar
| Asset | Ferramenta |
|---|---|
| textura de partícula (clarão, anel, brasa, detail, warp) | HLSL na Unreal (`unreal.md`) |
| flipbook de simulação (fogo, fumaça, faíscas) | Niagara Baker |
| malha de efeito (onda de choque, corte, feixe, escudo) | Blender, `scripts/blender/malhas_vfx.py` |
| flipbook de malha animada (anel abrindo, corte girando) | Blender, `flipbook_anel` |
| montar, animar e medir | Roblox |

Não use `generate_mesh` do Studio para VFX: gera objeto, sem a UV controlada que a
textura precisa.

## Regras
- Trabalhe só na coleção `COL_VFX`; a cena do usuário não é tocada.
- Não salve o `.blend` do usuário. Ao terminar, apague `COL_VFX` e os datablocks `VFX_*`.
- Confira a cena antes (`get_objects_summary`) e depois.

## `malhas_vfx.py`
```python
ns = {}; exec(open('.../scripts/blender/malhas_vfx.py', encoding='utf-8').read(), ns)
result = ns['gerar']('C:/pasta/saida')      # FBX + JSON por malha, com medidas
```

| Malha | Forma | UV | Triângulos |
|---|---|---|---|
| anel | coroa plana, raio 0,6 a 1 | U em volta, V para fora | 192 (duas faces) |
| corte | arco de 150° que afina | U ao longo, V na largura | 96 (duas faces) |
| cone | aberto, ponta embaixo, altura 2 | U em volta, V para cima | 256 |
| cupula | meia esfera aberta | U em volta, V do polo à borda | 256 |

Medida em metros do Blender = studs no Roblox (1:1 no `MeshSize`, `testado`). Depois
ajuste `Size` no Roblox: a malha escala junto.

O script confere sozinho, com `assert`: orçamento de triângulos, nenhum triângulo
degenerado, normal para fora, UV em 0..1, nenhum vértice solto. A emenda dos laços tem
vértices duplicados para o U ir de 0 a 1 sem salto.

## FBX
`axis_forward='-Z'`, `axis_up='Y'`, `mesh_smooth_type='FACE'`, sem animação nem leaf
bones. Reimportado no Blender: mesmo tamanho e eixo (`testado`). Escala na importação do
Roblox não foi medida (Import 3D faz upload); como `Size` é ajustável, isso pesa pouco.

## Testar no Roblox sem upload
O script grava também `VFX_<nome>.json`. `scripts/roblox/malha_editavel.luau` monta um
MeshPart dele com `AssetService:CreateEditableMesh` + `CreateMeshPartAsync`, em Play
(`testado` no Client). Conversão: Blender (x, y, z) → Roblox (x, z, -y) e V → 1 - V.
O MeshPart sai centralizado no próprio volume.

O que o teste mostrou (`testado`):
- O verso não aparece (`DoubleSided` falso). Por isso anel e corte saem com duas faces.
- `TextureContent` no MeshPart recebe luz e sombra: não brilha como partícula.
- O alfa da textura não recorta o MeshPart: o pixel transparente mostra a `Color`.
- Neon não faz brilhar uma malha com textura.
- `ForceField` com textura dá o brilho animado típico de VFX de malha.
- `SurfaceAppearance` criada em tempo de execução com `rbxasset://` não mostrou a textura
  (inconclusivo; testar com asset enviado).
- Textura radial (o `VFX_anel.png` de partícula) não serve em malha: use faixa
  (U ao longo, V na largura) ou textura tileável.

## Flipbook de malha
`flipbook_anel(saida_exr, textura=None)` renderiza o anel abrindo e sumindo em EEVEE e
grava o atlas 4x4 de 2048 no formato do Niagara Baker: quadro 0 vazio, efeito dentro da
metade central de cada quadro. Depois:
```powershell
python scripts/pos/flipbook_do_atlas.py atlas.exr VFX_flip_anel.png
```
`testado`: fundo com alfa 0 e o brilho caindo quadro a quadro. A cena (câmera, mundo,
resolução, view transform, objetos ocultos) volta ao estado anterior no fim.
Cuidado: mundo novo do Blender vem cinza (0,05), o que vira alfa; o script zera.

## Textura animada na própria malha (`FlipbookMalha.luau`)
A MeshPart não tem flipbook. O jeito é trocar a imagem inteira a cada quadro, a mesma
técnica do plugin Qwinkle's Particles 2.

**Preparar:**
1. Corte a spritesheet em quadros:
   ```powershell
   python scripts/pos/cortar_atlas.py VFX_flip.png quadros 4 --pular-vazios
   ```
2. Envie os quadros: cada um vira um asset. Upload é permanente: confirme antes.

**Tocar:** `Flip.tocar(malha, ids, { fps = 24 })`.
- Em MeshPart, troca `TextureID` e a UV da malha decide onde a imagem cai.
- Em Part, troca Decals nas faces pedidas.
- `Flip.preparar(ids)` pré-carrega os quadros. Chame no início da partida, não no golpe.

**Custo:** são N imagens na memória. Use quadros pequenos (128 a 256) e poucos (8 a 16).

**Quando usar:**
- partícula: use o flipbook do ParticleEmitter;
- malha (onda de choque, corte, coluna): use este módulo, que dá textura animada com
  forma 3D.

**[testado]** em Play, 12 verificações:
- Part: Decal criado, 4 quadros a 10 fps, para no fim, `laco`, `parar` idempotente, 2º `tocar` no mesmo alvo mantém 1 Decal, alvo tirado da árvore não vaza;
- MeshPart: `TextureID` troca e volta ao original;
- `SurfaceAppearance` é recusado;
- captura mostra a imagem renderizada.

## Cell Fracture (fragmentos de destruição)
**[testado]** Blender 5.3.1, add-on `bl_ext.blender_org.cell_fracture`, operador
`bpy.ops.object.add_fracture_cell_objects` chamado via MCP (`execute_blender_code`).
Alvo: o objeto `Cube` (laje 40x40x2, o "Block" do pedido); testei cópias, original intacto.

Parâmetros que importam: `source` ({'VERT_OWN'} usa vértices; `PARTICLE_OWN` usa partículas),
`source_limit` (nº de células), `source_noise`, `cell_scale` (VETOR, ex. `(1,1,0.2)`;
float dá erro), `recursion` + `recursion_source_limit` + `recursion_chance` (quebra as
peças de novo), `margin`, `use_sharp_edges`, `use_interior_vgroup`, `collection_name`,
`use_remove_original=False`. Passe `collection_name` ou as peças vão para a coleção da cena.

| Teste | Peças | Faces | Tempo |
|---|---|---|---|
| 10 células | 10 | 71 | 0,5 s |
| 100 | 100 | 1050 | 2,6 s |
| 300 | 300 | 4100 | 13,7 s |
| recursão 2 | 98 | 839 | 6,4 s |
| 98 mil vértices de origem, 30 células | 30 | 252 | 5,6 s (0,96 s após Decimate 10%) |

- **Qualidade:** células de Voronoi planas e bem formadas; volume total conservado
  (3198,6 de 3200). Cada peça tem poucas faces (7–14), boa para Roblox.
- **Controle fraco:** `VERT_OWN` agrupa células onde há vértices (bordas), e o tamanho varia
  muito (razão maior/menor de 16x a 400x; com `source_noise` ou recursão pode gerar
  lascas quase nulas). Para distribuição uniforme use partículas ou pontos próprios.
- **Cuidado:** malhas com muitos vértices ficam lentas (aplique Decimate antes); arestas
  não-manifold aparecem nas peças (~2 por peça), então confira antes de exportar.
- **Física:** 100 peças viram Rigid Body em um comando; 72 quadros simularam em 0,85 s.
  Serve para assar o movimento e exportar poses.
- **Geometry Nodes:** `Collection Info` com `Separate Children` entrega as 100 peças como
  instâncias (testado), prontas para Rotate/Scale Instances com ruído.
- **No Roblox Studio [testado]:** 5 peças (12–24 triângulos cada) montadas com
  `AssetService:CreateEditableMesh` + `CreateMeshPartAsync` a partir de vértices
  relativos ao centro da peça (Blender (x,y,z) vira Roblox (x,z,-y)). Tamanhos batem com
  o Blender (laje de 2 studs de espessura; 1 unidade do Blender = 1 stud). Montar leva
  0,08 s. Em Play, no **Server**, soltas de 10 studs sobre um chão, elas caíram, colidiram
  e pararam (velocidade 0, assentadas sobre a espessura certa). O pivô fica no centro do
  volume, então `Position` e rotação funcionam direto.
- **Armadilhas do Roblox:** OBJ e FBX locais via `rbxasset://` não carregam em
  `CreateMeshPartAsync` ("Failed to load mesh asset"); sem upload só o caminho do
  EditableMesh funciona. Mudar `Anchored` pelo datamodel **Client** não simula nada
  (a física é do Server).
- **Não testado:** upload real e Import 3D do FBX (escala e pivô), UV e textura nas peças
  (descartei UV no teste), `PARTICLE_OWN`, as 40 peças juntas (só 5 foram montadas),
  custo de GPU/CPU com muitas peças, celular.

Quando usar: fragmentos de laje, parede, pedra, vidro ou gelo (`Superficie.fragmentar`
com malhas prontas, estilhaços de quebra). Não use para rachadura fina (use rachadura
procedural) nem para poeira ou lascas pequenas (partículas).

## Rig e animação de personagem: Studio ↔ Blender [testado 2026-12-11, R6]
Fluxo montado e rodado de ponta a ponta com um R6 real, sem exportar arquivo e sem upload.

| Etapa | Automático? | Como / limite |
|---|---|---|
| Exportar o personagem do Studio | **não** | não há API de exportação; File > Export do Studio só oferece glTF e OBJ (sem FBX), por menu manual |
| Ler a malha de um asset por Luau | **não** | `CreateEditableMeshAsync` dá "no permission to load asset" (mesmo caso da imagem); só partes `Part` e Head sem asset têm forma conhecida |
| Ler o rig por Luau | sim | `execute_luau`: partes (tamanho, CFrame) e `Motor6D` (Part0, Part1, C0, C1) em JSON |
| Montar armature + skin no Blender | sim | ossos nos pivôs dos Motor6D (pivô = `Part0 * C0`; no R6 o quadril está em x=±1, a perna em ±0,5); caixas com 100% de peso no osso (skin rígido) |
| Pesos automáticos / ajuste | sim | `parent_set(type='ARMATURE_AUTO')`; ajuste por código; pintura fina com pincel não |
| FK e IK | sim | pose por quaternion no espaço do osso (`r3⁻¹ · R · r3`); IK por restrição (testado em rig de 3 ossos) |
| Animação de teste (ciclo de caminhada de 1 s, 13 poses) | sim | braços ±40°, pernas ±35°, giro de tronco 6°, balanço vertical 0,12 |
| Blender → Roblox | sim | por quadro, `delta = pose · rest⁻¹` em eixos Roblox (x, z, -y); no Luau: `Transform = (P0'·C0)⁻¹ · P1' · C1` com `P1' = O·delta·O⁻¹·rest` (O = origem no chão) |
| Criar o `KeyframeSequence` | sim | `Pose` em hierarquia HumanoidRootPart > Torso > membros, `Pose.CFrame` = Transform |
| Tocar com `Animator` | **não neste Play** | `RegisterActiveAnimationClip` só funciona em "Solo mode" (erro nos dois datamodels); sem isso a animação exige upload (permanente, pedir antes) |
| Validar o movimento | sim (substituto) | aplicar `Motor6D.Transform` interpolado no cliente: braço ±0,3, perna ±0,5, tronco sobe 0,09; capturas mostram a caminhada |

Armadilhas que custaram tempo:
- um `local function D` sombreou a tabela de dados `D` no Luau (use nomes distintos);
- o balanço do tronco saiu no eixo errado do osso Root (a posição de pose é no espaço do osso);
- cópia manual de dados do Blender para o Luau erra: confira por simetria entre quadros
  (a perna esquerda em t=0,083 e 0,417 deu +17,4° e em 0,583 deu -17,4°);
- o R6 do Roblox não tem skin: cada parte é rígida, então "pesos" só valem para malha própria.
Não testado: R15, malha com skin contínua, exportação de FBX/glTF do Studio para o Blender,
`Animator` real (precisa de Solo mode ou upload), IK exportado (o Roblox só recebe ossos
já assados).

## Avaliados e não adotados
- [uiverse](https://github.com/VynoxGames/claude-roblox-blender-skill-uiverse) (MIT):
  pipeline de criatura por Hunyuan3D (GPU 8 GB, licença com restrição regional).
  Adotamos as ideias de coleção própria e orçamento de triângulos; o resto não serve a VFX.
  O `shade_auto_smooth` dele falha em silêncio no Blender atual.
- [Sculta](https://github.com/wrong-nebula/sculta) (GPL-3.0): sólidos fechados por DSL.
  Malha de VFX é aberta, fina e depende de UV e alfa, que ele não cobre. Copiar o código
  traria a GPL.
