# ParticleEmitter: Detail Texture, Warp e Alpha Erosion

Levantado em 2026-12-10. É beta: reverifique antes de confiar.

Fonte principal: https://devforum.roblox.com/t/studio-beta-particleemitter-secondary-detail-texture-warp-and-alpha-erosion-effects/5016333

## Estado
- Studio Beta anunciado em 2026-12-04. Ativar: File > Beta Features >
  "Particle Emitter Detail & Warp Effects" e reiniciar o Studio.
- Durante o beta, o jogo publicado mostra as partículas **sem** os recursos.
- Sem data de lançamento encontrada. Staff avaliando levar a trails e beams.
- Verificado no Studio 0.750.0.7502041: as 19 propriedades existem e renderizam.

## Propriedades (19; também em ParticleEmitter2D)

| Grupo | Propriedades | Tipo | Padrão |
|---|---|---|---|
| Detail | DetailEnabled | bool | false |
| | DetailContent | Content | rbxassetid://114817445425875 |
| | DetailSize, DetailSquash | NumberSequence | 1 (Size) |
| | DetailRotation, DetailRotSpeed | NumberRange | 0 |
| | DetailScrollSpeedX / Y | NumberSequence | 0 |
| Warp | WarpEnabled | bool | false |
| | WarpContent | Content | rbxassetid://136564188360271 |
| | WarpSize, WarpSquash | NumberSequence | 1 (Size) |
| | WarpRotation, WarpRotSpeed | NumberRange | 0 |
| | WarpScrollSpeedX / Y | NumberSequence | 0 |
| Forças | BaseWarpStrength, DetailWarpStrength | NumberSequence | 1 |
| | AlphaErosion | NumberSequence | 0 |

NumberSequence aceita até 20 pontos. Em script: `e.DetailContent = Content.fromUri(id)`.

## Comportamento
- Warp lê R e G; 0,5 = sem deslocamento. Força 1 desloca cerca de 0,1 UV.
  Normal maps funcionam. Em flipbook, a distorção fica presa ao quadro.
- DetailWarpStrength exige Detail e Warp ligados.
- Leitura de terceiro (não confirmada pela Roblox,
  https://github.com/Anime-Vanguards/roblox-object-renderer/issues/17): o Detail
  substitui a cor da textura (misturando com branco pelo alfa do detalhe) e mantém o
  alfa dela; erosão = (alfa - e) / (1 - e), antes da Transparency; Detail cobre o
  quad uma vez em tamanho 1; rolagem em larguras de textura por segundo.

## O que cada um resolve (testado no impacto de faísca)

| Recurso | Bom para | Cuidado |
|---|---|---|
| Warp | anel e fumaça orgânicos, riscos que curvam | força alta destrói a silhueta |
| Alpha Erosion | dissolver rasgando em vez de só sumir | com Transparency junto, some cedo |
| Detail | veios e variação dentro de clarão e brasa | troca a cor da textura base |

Valores que funcionaram: Warp 0,2 a 3 (crescendo com a idade); erosão 0 até 30-55% da
vida e depois 0,8-0,95; rolagem 0,3-1,2; DetailSize 1,4-1,8.

## Custo (segundo o anúncio e o fórum)
- Cerca de 2x dados de vértice por partícula nos emissores que usam os recursos.
- Um draw call por emissor, como antes.
- Warp custa mais que Detail; textura de warp vai sem compressão (use 128 px).
- Pixels erodidos não são descartados: erosão não reduz overdraw.

## Não testado ainda
DetailWarpStrength, DetailSquash, WarpSquash, DetailRotation/WarpRotation fixos,
ParticleEmitter2D (há relato de crash em Vulkan com UI aninhada).
