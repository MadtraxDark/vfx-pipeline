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

## Avaliados e não adotados
- [uiverse](https://github.com/VynoxGames/claude-roblox-blender-skill-uiverse) (MIT):
  pipeline de criatura por Hunyuan3D (GPU 8 GB, licença com restrição regional).
  Adotamos as ideias de coleção própria e orçamento de triângulos; o resto não serve a VFX.
  O `shade_auto_smooth` dele falha em silêncio no Blender atual.
- [Sculta](https://github.com/wrong-nebula/sculta) (GPL-3.0): sólidos fechados por DSL.
  Malha de VFX é aberta, fina e depende de UV e alfa, que ele não cobre. Copiar o código
  traria a GPL.
