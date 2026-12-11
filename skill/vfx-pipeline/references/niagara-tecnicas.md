# Técnicas de Niagara adaptadas ao Roblox

Pesquisa de 2026-12-11. Situação de cada linha: `lido em fonte` (só li), `testado`
(rodou em Play) ou `suposição`. Niagara não roda no Roblox: o alvo é o princípio.
A skill já cobre blending, overdraw, flipbook, timing em quatro tempos, camadas por
frequência, malha com UV rolando e fratura (`fundamentos.md`, `receitas.md`). Aqui só entra
o que faltava ou foi corrigido.

## Fatos de Roblox confirmados nas docs [lido em fonte]
Fonte: [Particle emitters](https://create.roblox.com/docs/effects/particle-emitters) e
[ParticleEmitter](https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter).
- Um emissor cria até **400 partículas/s no PC e 100/s no celular**: `Rate` acima disso é
  perdido. Em `Emit(n)` o teto por emissor também vale; divida em vários emissores só se
  medir ganho.
- Overdraw: "quanto mais camadas de efeito transparente na tela, mais caro na GPU".
- Flipbooks custam memória: com pouca memória o cliente **desliga os flipbooks**
  sozinho (provável em celular antigo). Reusar textura custa menos que ter várias únicas.
  O efeito precisa ficar aceitável **sem** o flipbook animado (primeiro quadro estático).
- `FlipbookLayout` aceita 2x2, 4x4, 8x8 e `Custom` (`FlipbookSizeX/Y`); a imagem precisa
  ser múltiplo exato da grade e levar espaço transparente entre quadros (mip).
- Garoa e respingos: partículas de chuva em área grande batem no limite rápido; no celular
  o limite é bem menor (reduzir `Rate`, `Lifetime` e área).

## Técnicas (como é no Niagara → por que ajuda → no Roblox → assets → custo)
| Técnica | Niagara | No Roblox | Assets | Custo / limite | Situação |
|---|---|---|---|---|---|
| Flipbook com motion vectors (blend entre quadros) | `Flipbook_MotionVectors` + SubUV blend deixam a animação lenta sem "degrau" ([tutorial](https://forums.unrealengine.com/t/community-tutorial-level-up-your-flipbooks-with-motion-vectors-and-subuv-blending-unreal-5-tutorial/2694470), [Flipbook Baker](https://dev.epicgames.com/documentation/unreal-engine/niagara-flipbook-baker-quick-start-guide-in-unreal-engine)) | Não existe blend de quadros. Aproximar com mais quadros (16 em vez de 8) e `FlipbookFramerate` alto; ou dois emissores defasados em meio quadro | atlas do `flipbook_do_atlas.py` com mais quadros | mais quadros = mais memória (e desliga em celular fraco) | lido em fonte |
| Motion vectors só cobrem a silhueta | mesma fonte: o blend só acontece onde as silhuetas de N e N+1 se sobrepõem | vale como alerta: flipbook com movimento grande entre quadros "pisca" | gerar quadros com deslocamento pequeno | — | lido em fonte |
| Curl noise / turbulência | campo de ruído que gira a velocidade, dá fluidez natural; força muito alta, combinar com campo grande + turbulência pequena ([Unity Turbulence](https://docs.unity3d.com/Packages/com.unity.visualeffectgraph@17.0/manual/Block-Turbulence.html) tem os mesmos tipos) | `ParticleEmitter` tem `Acceleration`, `Drag`, `VelocityInheritance` e `Speed`; turbulência real só por script (mover Attachments com ruído) ou o `Warp` do beta | — | script por partícula é caro; só em poucos emissores | lido em fonte (turbulência por script: suposição) |
| Dissolve / erosão | limiar animado sobre uma máscara em tons de cinza; o pixel some por etapas, não por fade ([erosão](https://vfxdoc.readthedocs.io/en/latest/shaders/alpha-erosion/)); mapa de erosão sem sRGB | `Alpha Erosion` só no beta (`recursos-particulas.md`); sem beta: trocar quadros de um flipbook que já foi erodido no Blender/pós, ou `Transparency` + `Size` por Tween | flipbook de erosão pré-gerado (`scripts/pos`) | flipbook = memória; beta não vale no jogo publicado | lido em fonte |
| Máscaras em canais RGBA | uma textura carrega 3–4 máscaras (uma por canal); canais R e B têm menos degraus que G, o que causa banding ([realtimevfx](https://realtimevfx.com/t/what-is-your-alpha-opacity-mask-clip-erode-animation-workflow-like/7705)); passar valor fora de 0–1 e saturar dá borda dura em máscara suave ([Battlerite](https://realtimevfx.com/t/battlerite-erosion-ue4/4706)) | `ParticleEmitter.Texture` usa RGB × cor e A como máscara, sem canal por máscara. Alternativa: uma textura por camada, ou fundir máscaras no pós (`montar_alfa.py`) | atlas com várias formas num só arquivo | menos arquivos = menos memória | lido em fonte |
| Color ramp por vida | cor muda com a idade da partícula | `ColorSequence` no `Color` do emissor [testado em receitas]; para malha, alfa por vértice (ver abaixo) | — | grátis | testado (emissor) |
| Alfa/cor por vértice em malha | degradê vertical na malha sem textura | `EditableMesh:AddColor` + `SetFaceColors` aceitam alfa; construído no Edit sem erro e com tamanho certo | procedural em Luau | **bloqueado em Play**: ver abaixo | parcial |
| Timing e impacto | 12 princípios aplicados a VFX; "overshoot" dá o estalo do impacto; hit stop congela atacante e alvo no contato; impact frames monocromáticos ([GDC Skullgirls](https://gdcvault.com/play/1020575/Animation-Bootcamp-Fluid-and-Powerful), [Zip! Thwack! Ping!](https://gdcvault.com/play/1025301/contactUs)) | Já em `fundamentos.md`. Faltava hit stop: congelar `AssetPlaybackSpeed`/animação 2–4 quadros no contato, e quadro de contraste (clarão branco) via `Ajustes.tela` | — | grátis | lido em fonte |
| Estilizado | direção de arte primeiro, depois forma ([Art Directing VFX for Stylized Games](https://gdcvault.com/play/1024715/Art-Directing-VFX-for-Stylized)) | paleta do jogo + silhueta em cinza (`avaliacao.md`) | — | — | lido em fonte |

## Bloqueio descoberto hoje: EditableMesh em Play [testado]
No place "Teste", em Play (Client **e** Server), `EditableMesh:AddVertex`/`AddColor` falham
com "EditableMesh is not accessible. Go to the Security tab in Experience Settings".
`CreateEditableMesh()` em si passa. No Edit funciona (contexto de plugin). MeshPart criado
no Edit e levado ao Play não rendeu na captura. Portanto malha procedural em runtime
depende de **"Allow Mesh / Image APIs"** ligado no experience. Isso corrige a frase da skill
"funciona no Play sem upload": só com a opção ligada. Mudar essa opção é decisão do dono do
jogo (muda configuração do experience); não alterei.
Plano B sem a opção: gerar a malha no Blender (`malhas_vfx.py`) e fazer upload (pedir antes).

## Crítica dos efeitos da skill (rubrica `avaliacao.md`)
Não rodei capturas novas nesta rodada; a nota abaixo é de leitura do código e das
medições anteriores.
- **Impacto de faísca (`VFX.luau`):** pool, teto 24 e corte por distância bons (desempenho
  3 na medição de 2026-12-10). Fraco: sem camada de clarão/contraste própria e sem
  hit stop; `EmitCountMobile` só reduz contagem, não troca flipbook por quadro estático.
  Nota estimada: desempenho 3, contraste 1, camadas 2. `suposição` até capturar.
- **Cratera (`Superficie.cratera`):** nota 2 registrada; faltam clarão integrado e feixes
  saindo das frestas.
- **Onda de choque com malha (`receitas.md`):** só o visual parado foi testado; a animação
  (Tween de `Size` e `Transparency`) é `suposição`. Pendente de teste em Play.

## Plano priorizado
| # | Melhoria | Impacto | Custo | Esforço | Depende de |
|---|---|---|---|---|---|
| 1 | Hit stop + quadro de clarão no impacto (`Ajustes`) | alto | baixo | baixo | nada |
| 2 | Testar de verdade a onda de choque animada (Tween) e fixar a receita | médio | baixo | baixo | anel do Blender ou ForceField |
| 3 | Forma `coluna` em `malhas_vfx.py` + degradê vertical por textura | alto | médio | médio | upload ou JSON no Edit |
| 4 | Fallback do flipbook (primeiro quadro estático em celular fraco) | médio | baixo | baixo | nada |
| 5 | Alfa por vértice em malha procedural | médio | baixo | baixo | opção "Allow Mesh / Image APIs" |
| 6 | Turbulência por script em poucos emissores | médio | médio | médio | medir CPU |
| 7 | Dissolve por flipbook de erosão pré-gerado | médio | médio | médio | memória de flipbook |

## Não feito nesta rodada
Os 2 protótipos planejados (coluna e onda com alfa por vértice) **não foram concluídos**:
o bloqueio acima impediu o teste em Play. O código rascunhado não entrou no repositório.
Sem captura nova dos efeitos existentes e sem medição em celular.
