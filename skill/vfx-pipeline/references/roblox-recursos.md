# Recursos de VFX do Roblox: o que importa

Esta referência complementa `roblox.md`, que cobre o fluxo, o upload e os testes.

Cada linha traz a situação do fato:
- **[doc]**: lido na página oficial do Creator Hub em 2026-12-11. A versão `.md` existe:
  acrescente `.md` à URL de `create.roblox.com/docs/reference/engine/classes/NOME`.
- **[testado]**: medido no Studio por este pipeline.
- **[comunidade]**: veio de fórum e ainda não foi testado.

Reconfira antes de depender de um valor: a plataforma muda.

## ParticleEmitter

- **Flipbook [doc]:**
  - grades predefinidas de 2x2, 4x4 e 8x8; `Custom` usa `FlipbookSizeX/Y`;
  - a textura precisa ser múltiplo exato da grade;
  - o FPS máximo é 30;
  - `OneShot` ignora o FPS e distribui os quadros na vida da partícula: use para
    explosão;
  - `FlipbookStartRandom` com FPS 0 dá um quadro fixo sorteado por partícula: use para
    variar pedras e faíscas;
  - `FlipbookBlendFrames` faz crossfade entre quadros.
- **Luz [doc]:**
  - `LightEmission`: 0 é mistura normal e 1 é aditivo;
  - `LightInfluence`: 0 ignora a luz do mundo;
  - `Brightness` só vale com `LightInfluence` 0;
  - o padrão de `LightInfluence` é 1 no Studio e 0 com `Instance.new`, então sempre
    defina;
  - partícula não ilumina o ambiente: use PointLight.
- **Orientação [doc]:**
  - `VelocityParallel`: estica na direção do movimento (faíscas, chuva);
  - `VelocityPerpendicular`: fica deitada no plano (anel no chão, rachadura em partícula);
  - `FacingCameraWorldUp`: gira só em Y (chamas).
- **Movimento [doc]:**
  - `Drag`: taxa de freio exponencial (velocidade cai à metade a cada 1/Drag s; maior = freia mais rápido);
  - `Squash`: maior que 0 estica na vertical;
  - `ZOffset` em studs, positivo para a câmera: resolve partícula entrando em parede;
  - `LockedToPart` ou `VelocityInheritance = 1`: segue a peça que a emite.
- **Forma [doc]:** em disco, `ShapePartial` é o raio interno (1 = só a borda: anel de
  poeira). Em esfera, é o ângulo (0,5 = meia cúpula).
- **Texturas e flipbooks testados em Play [testado]:** ver `recursos-particulas.md` e
  `aprendizados.md`.

## Beam e Trail

- **Beam [doc]:**
  - curva Bézier com `CurveSize0/1` ao longo do eixo X dos attachments;
  - `Segments` de 10 por padrão: aumente para curvas;
  - `TextureMode`:
    - `Stretch` repete N vezes no feixe inteiro;
    - `Wrap` e `Static` repetem a cada `TextureLength` studs;
  - `TextureSpeed` em ciclos por segundo; `SetTextureOffset` sincroniza;
  - `Brightness` vai até 10000 com `LightInfluence < 1`;
  - para empilhar feixes nos mesmos attachments, use `ZOffset`.
- **Raio e feixe [testado]:** uma linha quebrada de Beams com attachments compartilhados
  e duas camadas, núcleo e brilho (ver `estudos/relampago.md`).
- **Trail [doc]:**
  - `Lifetime` de 0,01 a 20 s;
  - `MinLength` cria segmento só depois de mover essa distância;
  - `WidthScale` multiplica a distância entre os attachments;
  - `TextureMode.Static` "carimba" no mundo (pegadas, marcas de pneu);
  - `Enabled = false` deixa o rastro terminar; `Clear()` apaga na hora.

## Malhas, texturas e superfícies

- **MeshPart com textura [testado]:**
  - é iluminado e não brilha;
  - o alfa não recorta: aparece a Color;
  - Neon não faz malha texturizada brilhar;
  - ForceField com textura brilha;
  - a face de trás não aparece: use `duas_faces` (ver `blender.md`).
- **EditableMesh [doc + testado]:**
  - limite de 60.000 vértices e 20.000 triângulos;
  - orçamento de memória restrito no cliente;
  - em jogo publicado, só funciona com "Allow Mesh / Image APIs" ligado;
  - `CreateMeshPartAsync(Content.fromObject(em))` funciona sem upload **no Edit**; em Play só
    com "Allow Mesh / Image APIs" ligado: em 2026-12-11 no place de teste (opção desligada)
    `AddVertex`/`AddColor` deram "EditableMesh is not accessible" no Client e no Server
    [testado, ver `niagara-tecnicas.md`];
  - destrua o EditableMesh depois;
  - prefira os métodos em lote.
- **EditableImage [doc]:**
  - no máximo 1024x1024, sem redimensionar;
  - só uma é atualizada por quadro na tela;
  - mesma permissão de API do EditableMesh;
  - serve para textura gerada em jogo, como uma máscara de rachadura que cresce.
- **Texture [doc + testado]:**
  - `StudsPerTile` repete em vez de esticar;
  - os eixos seguem a peça: ela gira e o padrão gira junto;
  - `OffsetStudsU/V` alinha o padrão com o chão [testado, `superficie.md`].
- **Decal [doc]:**
  - `Color3` só tinge, e o fórum diz que valores maiores que 1 brilham [comunidade, não
    testado];
  - o brilho oficial vem de `EmissiveMaskContent` + `EmissiveStrength`, o que torna o
    Decal PBR;
  - `ZIndex` ordena na mesma face.
- **SurfaceAppearance [doc]:**
  - a maioria das propriedades não muda por script em tempo de execução;
  - com `AlphaMode.Transparency` e `Transparency ≥ 0,02`, a mistura é suave, mas a
    oclusão fica pior;
  - a criação em tempo de execução com `rbxasset` foi inconclusiva [testado].

## Terrain

- **[doc]:**
  - célula de 4 studs;
  - `FillBall`, `FillBlock`, `FillCylinder` e `FillWedge` sobrescrevem;
  - leitura e escrita em massa: `ReadVoxelChannels` / `WriteVoxelChannels`;
  - `Decoration` liga a grama animada.
- **[testado]:**
  - `FillBlock` no cliente funciona localmente, mas o raycast só vê no quadro seguinte;
  - a cor do material vem de `Terrain:GetMaterialColor`;
  - a grama cobre frestas planas.
- **Cratera de verdade (furo) com `FillBall(..., Air)`:** é permanente e muda a colisão.
  Cabe em gameplay destrutível, não em VFX passageiro.

## Pós-processamento e iluminação

- **Regras gerais [doc]:**
  - só vale em `Lighting` ou `CurrentCamera`;
  - várias instâncias se compõem.
- **ColorCorrection:**
  - `Brightness` vai de -1 (preto) a 1 (branco);
  - `Saturation` -1 é cinza;
  - `TintColor` multiplica.
  - Use uma instância **própria do efeito**, criada e destruída por ele [testado no
    relâmpago].
- **Bloom:**
  - `Threshold` 1 faz só o branco puro brilhar;
  - `Size` em pixels.
- **DepthOfField:** `FocusDistance` e `InFocusRadius` em studs. Pode pesar em aparelho
  fraco.
- **Flash de tela:** ColorCorrection com Brightness de 0,3 a 0,5, voltando em 0,1 a
  0,35 s (Quad Out). Atenue pela distância da câmera e respeite
  `GuiService.ReducedMotionEnabled` [testado no relâmpago].
- **PointLight** acompanhando o impacto, com sombra só no PC [testado].

## Ajustes de efeito (`scripts/roblox/Ajustes.luau`)

As ideias vieram do plugin Qwinkle's Particles 2 (site lido em 2026-12-11). O código é
próprio.

- **`sequencia(curva, de, ate, pontos?, envelope?)`:** gera uma NumberSequence (2 a 20
  pontos, o limite do Roblox) a partir de:
  - `"sino"`, `"pulso"`;
  - um nome de `EasingStyle` ou `{ estilo, direcao }`;
  - uma função.
  Substitui o editor de curva: `Size = sequencia("sino", 0, 4)` e
  `Transparency = sequencia({ "Quad", "In" }, 0, 1)`.
- **`animar(inst, { Prop = { de, ate, curva } }, duracao, fim?)`:**
  - anima números e Color3 num único Heartbeat;
  - devolve a função que cancela;
  - para sozinho se a instância sair do jogo.
  Serve para luz, Beam e qualquer propriedade sem Tween adequado.
- **`tela(classe, alvo, duracao)`:** cria um ColorCorrection, Bloom, Blur ou
  DepthOfField próprio, anima e destrói. É o flash do relâmpago generalizado.
  - Respeite `GuiService.ReducedMotionEnabled` no chamador;
  - no máximo 3 flashes por segundo.
- **`escalar(raiz, tamanho, tempo?)`:** escala o efeito inteiro de uma vez, no lugar.

  | Recurso | Escalado por `tamanho` | Escalado por `tempo` |
  |---|---|---|
  | ParticleEmitter | Size, Speed (÷tempo), Acceleration (÷tempo²) | Lifetime, Drag, RotSpeed, FlipbookFramerate, Rate |
  | Beam | Width, CurveSize, TextureLength | TextureSpeed |
  | Trail | MinLength, MaxLength | Lifetime |
  | Luz | Range (até 60) | — |
  | Attachment | Position | — |

  Não mexe em Parts. Aplique numa cópia.
- **[testado]** em Play, 28 verificações: curvas, animar, cancelar, tela (cria e se destrói), escalar (valores batem) e entradas inválidas.

## Animação e tempo

- **TweenService:**
  - roda no cliente e é barato;
  - `Back Out` dá o "pop" de surgimento;
  - `Quad In` dá a saída que acelera (afundar).
  - Nunca use Tween em VFX no servidor.
- **RunService:**
  - `BindToRenderStep` em `Camera.Value - 2` sincroniza o efeito com a câmera;
  - o camera shake desfaz antes e reaplica depois da câmera (`CameraShake.luau`);
  - para capturas de teste, câmera presa em `Last + 10` [testado].
- **Um relógio só por efeito:** fases definidas por tempo desde o início, num único
  callback. Evita `task.wait` encadeado que desalinha sob lag.
