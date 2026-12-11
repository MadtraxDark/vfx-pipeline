# ParticleEmitter: Detail Texture, Warp e Alpha Erosion

Levantado em 2026-12-10. É beta: reverifique antes de confiar.

Fonte principal: [anúncio no DevForum](https://devforum.roblox.com/t/studio-beta-particleemitter-secondary-detail-texture-warp-and-alpha-erosion-effects/5016333)
(2026-12-04). O que não tem outra marcação nesta página vem dela (`lido em fonte`).

## Estado
- Studio Beta. Ativar: File > Beta Features > "Particle Emitter Detail & Warp Effects" e
  reiniciar o Studio. Para `ParticleEmitter2D`, ligar também "UI Particles".
- Durante o beta, o jogo publicado mostra as partículas **sem** os recursos.
- Sem data de lançamento encontrada. Staff avaliando levar a trails e beams.
- `testado` no Studio 0.750.0.7502041: as 19 propriedades existem e renderizam.

## Propriedades (19; também em ParticleEmitter2D)

| Grupo | Propriedades | Tipo | Padrão |
|---|---|---|---|
| Detail | DetailEnabled | bool | false |
| | DetailContent | Content | rbxassetid://114817445425875 (nuvem) |
| | DetailSize, DetailSquash | NumberSequence | 1 (Size) |
| | DetailRotation, DetailRotSpeed | NumberRange | 0 |
| | DetailScrollSpeedX / Y | NumberSequence | 0 |
| Warp | WarpEnabled | bool | false |
| | WarpContent | Content | rbxassetid://136564188360271 (ruído simplex) |
| | WarpSize, WarpSquash | NumberSequence | 1 (Size) |
| | WarpRotation, WarpRotSpeed | NumberRange | 0 |
| | WarpScrollSpeedX / Y | NumberSequence | 0 |
| Forças | BaseWarpStrength, DetailWarpStrength | NumberSequence | 1 |
| | AlphaErosion | NumberSequence | 0 |

NumberSequence aceita até 20 pontos. Em script: `e.DetailContent = Content.fromUri(id)`.

## Comportamento
- Uma camada só aparece com o `Enabled` ligado e o `Content` preenchido.
- Warp lê R e G como deslocamento de UV; 0,5 (128) = parado. Força 1 desloca cerca de
  0,1 UV nos canais cheios. Em flipbook, a distorção fica presa ao quadro (`testado`).
- Detail herda `Size` e `Squash` da partícula. É composto **depois** da erosão e nunca
  aumenta a opacidade.
- AlphaErosion: 0 não altera; perto de 1, as áreas de alfa baixo somem primeiro e as de
  alfa alto continuam nítidas até o fim. Pixels totalmente erodidos não são descartados
  (resposta do staff).
- DetailWarpStrength exige Detail e Warp ligados.
- Leitura de terceiro, não confirmada pela Roblox
  ([issue](https://github.com/Anime-Vanguards/roblox-object-renderer/issues/17)): o Detail
  substitui a cor da textura (misturando com branco pelo alfa do detalhe) e mantém o
  alfa dela; erosão = (alfa - e) / (1 - e), antes da Transparency; Detail cobre o
  quad uma vez em tamanho 1; rolagem em larguras de textura por segundo.

## O que cada um resolve (`testado` no impacto de faísca)

| Recurso | Bom para | Cuidado |
|---|---|---|
| Warp | anel e fumaça orgânicos, riscos que curvam | força alta destrói a silhueta |
| Alpha Erosion | dissolver rasgando em vez de só sumir | com Transparency junto, some cedo |
| Detail | veios e variação dentro de clarão e brasa | troca a cor da textura base |

Valores que funcionaram: Warp 0,2 a 3 (crescendo com a idade); erosão 0 até 30-55% da
vida e depois 0,8-0,95; rolagem 0,3-1,2; DetailSize 1,4-1,8.

## Projetar a textura para cada recurso
- **Erosão** precisa de alfa em degradê (`testado`): com o miolo saturado, erosão 0,8
  ainda mostrava um bloco sólido; sem saturação, rasga em pedaços.
- **Detail** substitui a cor (`testado`): textura quase branca lava a partícula. Use base
  escura com veios claros. A cor ainda é multiplicada por `Color`: base escura com `Color`
  laranja fica vermelha; para manter a cor do detalhe, use `Color` branco.
- **Warp** (`testado`, com o warp procedural em quadro parado): força 0,35 ondula o anel,
  1 já enrola bem, 3 desfaz a silhueta.
- **Warp** precisa de ruído suave e tileável (`suposição`). Ruído fino vira chuvisco.
- **Detail** precisa ser tileável nos dois eixos, porque vai rolar (`suposição`).

## Custo
- 2x dados de vértice por partícula nos emissores que usam os recursos. Os demais seguem
  no caminho antigo, sem custo extra.
- O agrupamento em draw calls (batching) não muda.
- Warp custa mais que Detail; textura de warp vai sem compressão (use 128 px).
- Muita área de tela com as duas camadas pode pesar em alguns aparelhos.
- Erosão não reduz overdraw.

## Alternativa que funciona em jogo publicado
Enquanto for beta, o que dá para usar publicado: flipbook (dissolução e distorção
"assadas" nos quadros), `Squash`, `Transparency` e `Size` em curva, `Color` ao longo da
vida e camadas separadas de emissores. Veja `receitas.md`.

## Não testado ainda
DetailWarpStrength, DetailSquash, WarpSquash, DetailRotation/WarpRotation fixos,
ParticleEmitter2D (há relato de crash em Vulkan com UI aninhada).
