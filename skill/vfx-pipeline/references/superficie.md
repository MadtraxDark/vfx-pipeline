# Rachaduras, crateras e detritos no chão

Script: `scripts/roblox/Superficie.luau` (só no cliente). Testado no Studio em Play em
2026-12-11, com Part com Texture e com Terrain.

## O que a referência mostrou (Wind Moveset, ver `analises/wind-moveset.md`)

A rachadura é **geometria real, não textura**. Três evidências na análise quadro a quadro:
- as placas fazem sombra no chão e mudam de luz conforme a inclinação;
- a silhueta sai do plano: placas grandes ficam de pé em 51 s;
- o grid do chão continua por cima das placas, ou seja, elas copiam o visual do chão.

Como funciona:
- **Surgimento:** quase tudo aparece em um único quadro, escondido sob um clarão de 2 a 3
  quadros (13,65 a 13,80 s).
- **Saída:** as placas afundam devagar ao longo de 1,5 a 2 s. Longe do centro, sobram
  frestas finas e escuras.

Não é EditableMesh nem Terrain: é o mesmo truque dos módulos de cratera da comunidade,
feito com capricho.

## Por que funciona

- **Cópia do chão:** o raycast lê Material, MaterialVariant e Color do chão, e as Textures
  da face Top são clonadas. Sem isso, as placas parecem objetos soltos em cima do chão.
- **Textura alinhada:** o deslocamento da Texture é calculado a partir do canto da face
  Top (`OffsetStudsU = d · RightVector`, `OffsetStudsV = d · LookVector`). Assim o padrão
  continua na placa. Verificado só em placa sem giro em Y. Em placa girada, o padrão gira
  junto, e de longe isso não aparece.
- **Fundo escuro:** um disco escuro fica logo acima do chão, sob as placas. As frestas
  entre elas viram buraco. Ele termina na borda interna do anel de fora, porque as falhas
  desse anel precisam mostrar o chão, não o disco.
- **Pouca inclinação e espessura fina (11°, 0,7):** a placa parece chão quebrado, não pedra
  solta. Com 22° e 1,2 ficou com cara de "anel de pedras" genérico.
- **Irregularidade:** variação de raio, giro em Y e falhas no anel de fora tiram o círculo
  perfeito. A borda passa a ser feita pelas rachaduras.
- **Rachaduras finas:**
  - são Parts de 0,05 de altura, a +0,03 do chão, com afinamento ao longo da linha;
  - têm zigue-zague de ±0,5 rad por segmento e ramos com 25% de chance;
  - a sequência dá a propagação: começam em `inicio` = raio da cratera.

## Parâmetros (padrões)

| Função | Principais | Efeito |
|---|---|---|
| `cratera` | raio 12, aneis 4, largura 3.2, espessura 0.7, inclinacao 11, irregular 0.3 | quantidade de placas ≈ 2πr/largura por anel |
| | subida 0.08 s (Back Out), permanencia 3, dissipacao 1.2 | sai afundando |
| `rachaduras` | linhas 8, comprimento 26, segmento 3, largura 0.45, propagacao 0.25 s, ramos 0.25 | some por transparência |
| `detritos` | quantidade 12, tamanho {0.6, 2.2}, velocidade 30, altura 45 | física local; encolhe e some |

Teto global: `Superficie.MaxPecas = 400`. Pool reaproveitado. Peças destruídas por fora
(ClearAllChildren, troca de mapa) são detectadas por `Destroying` e não voltam ao pool.

## Medido

| Situação | Valor |
|---|---|
| Uma cratera completa | 120 peças: 51 placas, 55 segmentos de fresta e 14 detritos |
| Criação | 5,7 ms de CPU no quadro do disparo (Studio, PC) |
| Fim do ciclo | vivas = 0, filhos = 0 |
| Reuso após destruir 2 peças por fora | o pool continuou correto (49 reaproveitadas) |

## Limites e o que evitar

- **5,7 ms num quadro é um pico.** Em celular, use raio menor ou menos anéis. Se quiser,
  divida o disparo em 2 quadros: placas no primeiro, rachaduras no segundo.
- **Terrain:** a cor vem de `Terrain:GetMaterialColor`, sem textura. A grama decorativa
  (`Terrain.Decoration`) cobre as frestas finas. Em grama, use `largura` maior ou só a
  cratera.
- **Edição de Terrain no cliente** precisa de um quadro antes do raycast enxergar.
- **Chão inclinado:** a base segue a normal do raycast, mas só o chão plano foi testado.
- **Não rode no servidor:** Tween e física de detritos devem ficar no cliente, com um
  evento disparando o efeito em cada cliente.
- **Não use EditableMesh para isso:**
  - há teto de memória no cliente;
  - em jogo publicado, precisa da opção "Allow Mesh / Image APIs" ligada;
  - o resultado visual é o mesmo das placas.
  - Deformação real só se justifica em terreno destrutível de gameplay.

## Receita completa (como no vídeo)

1. **Quadro 0:**
   - clarão (Neon ou ColorCorrection com Brightness 0.3 a 0.5, por 0,1 s);
   - camera shake;
   - `cratera` + `rachaduras(inicio = raio)` + `detritos`.
2. **Quadros 1 a 10:** feixes ou faíscas saindo das frestas e poeira rasteira.
3. **3 s:** placas afundam e frestas somem. Sobram poucas frestas longas, se quiser
   permanência.
