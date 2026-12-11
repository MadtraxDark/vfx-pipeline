# Análise: "Wind Moveset | Roblox Studio VFX"

O vídeo foi enviado pelo usuário: 1920x1080, 59,94 fps, 62,4 s.

Os quadros não entram no repositório. Para regerar as folhas, use
`scripts/analise/quadros.py`.

Os tempos são do vídeo. O criador não foi identificado na busca: só o título existe.

## Cena

- Baseplate com a textura de grid do modelo padrão e céu nublado.
- Iluminação quente e contraste alto: ColorCorrection ou Atmosphere.
- A cor dos golpes é verde-limão sobre branco, com núcleo quase branco.

## Habilidades

| Tempo | Golpe | Camadas | Técnica provável | Confiança |
|---|---|---|---|---|
| 2,0 s | Corte | arco verde em volta do personagem | Beam ou malha de arco com textura rolando | média |
| 4,7 s | Carga na mão | esfera verde com anel | partículas aditivas + bola Neon pequena | média |
| 8,9–9,6 s | Disparo | anel na mão (q533) → feixe + anéis concêntricos (q551) → partículas e frestas no chão (q557+) | Beam com textura em Stretch, malhas de anel e rachaduras curtas ao longo da trajetória | alta |
| 13,2–16 s | Pisão (principal) | ver abaixo | geometria | alta |
| 18,3–19,2 s | Pisão 2 | o mesmo, com menos placas e mais frestas | geometria | alta |
| 21–26 s | Tornado | trails verdes em espiral e anéis | Trails em attachments girando + malha de anel | média |
| 30,3–33 s | Anel de ar | anel branco no ar, depois "coroa" de pedras e lâminas brancas | malha de anel (cilindro aberto) com textura de gradiente; pedras com física | média |
| 35,6 s | Explosão branca | colunas brancas e cubos voando | malhas de cilindro com textura alfa + detritos | média |
| 44,3–46,8 s | Rasgo no chão | linha de frestas → blocos gigantes e "sangue" escuro | placas grandes com física; partículas escuras de respingo | média |
| 50,2–52 s | Lua crescente | meia-lua branca → explosão em leque → placas gigantes de pé | malhas de crescente com textura e Neon; placas copiando o chão (grid visível) | alta |

## O pisão principal (13,2–16 s), quadro a quadro

| Quadro | ms após q791 | O que acontece |
|---|---|---|
| q791–q803 | 0–200 | **Antecipação:** pedrinhas no ar e um anel fino de poeira no chão |
| q806–q809 | 250–300 | Colunas translúcidas verde-claras sobem do pé (cilindro aberto, alfa em degradê vertical) |
| q812 | 350 | Disco verde translúcido no chão (malha de cilindro chato), outra onda de antecipação |
| q815 | 400 | **Quadro vazio:** contraste antes do golpe |
| q818–q821 | 450–500 | **Impacto:** lâminas triangulares enormes, quase brancas, cobrindo a tela. Elas escondem a troca de geometria |
| q824 | 550 | **Já está tudo lá:** cratera de placas, frestas radiais e o personagem afundado no centro |
| q827–q839 | 600–800 | Feixes verdes verticais saindo das frestas (Beams ou partículas esticadas), alguns tampando a câmera |
| q842–q854 | 850–1050 | Os feixes afinam e sobem; brilhos pequenos |
| 14,5–15,0 s | — | Cratera parada |
| 15,5–16,0 s | — | Placas afundam e frestas finas somem por último |

**Conclusão:** placas reais que copiam o chão, um fundo escuro e frestas planas. O
surgimento fica mascarado por um clarão de 2 a 3 quadros. O timing tem quatro tempos:
- antecipação: 450 ms;
- impacto: 100 ms;
- energia saindo: 500 ms;
- permanência e dissipação: cerca de 2,5 s.

## O que a skill não tinha

Entrou em `lacunas.md`.

Fechado nesta rodada:
- cratera e rachaduras (`Superficie.luau`);
- análise de vídeo (`quadros.py`).

Em aberto:
- malha de crescente;
- coluna de cilindro aberto com textura em degradê (o `malhas_vfx.py` tem cone e cúpula,
  falta o cilindro aberto);
- trails em espiral;
- respingo escuro.
