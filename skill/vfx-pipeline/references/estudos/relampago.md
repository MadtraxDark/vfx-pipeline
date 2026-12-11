# Estudo de caso: relâmpago cinematográfico (Roblox)

Fonte: um efeito de relâmpago feito numa conversa anterior. A conversa não estava mais
acessível; este estudo foi feito lendo o código que ficou no place (somente leitura).

Nada do jogo entra aqui: nomes, IDs e valores específicos ficaram de fora. O que segue
é a técnica.

## Estrutura

Quatro fases, controladas por um único `BindToRenderStep` antes da câmera
(`Camera.Value - 2`). Assim, raio, luz, partículas e tremor mudam no mesmo quadro.

| Fase | Duração | Camadas |
|---|---|---|
| Carga | 1,5 s | sucção de partículas para o alvo, crepitar, aura, nuvem no céu, relampejos (2 picos em 28% e 66%), luz pulsando com `math.noise`, tremor leve crescendo com p³, arcos curtos cada vez mais frequentes |
| Líder | últimos 0,22 s da carga | o tronco "desce" revelando segmentos aos poucos, fino e fraco |
| Golpes | 3 golpes em 0, 0,23 e 0,40 s, com força 1, 0,7 e 0,45 | raio redesenhado a cada 40 ms com tremor, ramos e sub-ramos, flash de tela (ColorCorrection) atenuado pela distância, onda de choque ForceField, camera shake com soco de FOV |
| Resíduo | 2,6 s | arcos rastejando no chão, brasas e vapor com taxa caindo com resto^1,5, atmosfera voltando |

## O que deu qualidade

- **Forma por deslocamento de ponto médio:** o deslocamento cai pela metade a cada nível
  (×0,52). Isso dá quinas em várias escalas, como um raio de verdade.
- **Raio feito de Beams:** os attachments são compartilhados, e há duas camadas, núcleo
  branco e brilho azul. A largura afina na ponta.
- **Rig reaproveitado (pool):** a primeira execução pré-carrega as texturas com
  `ContentProvider:PreloadAsync`, então o primeiro raio não sai em branco.
- **Cache de NumberSequence de transparência:** são 24 níveis, para não alocar a cada
  quadro.
- **Atmosfera local:** um ColorCorrection próprio é criado e destruído no fim. O
  `Lighting` do jogo nunca é alterado.
- **Ritmo:** cada golpe seguinte é mais fraco, e o limite é de 3 por segundo (WCAG 2.3.1).
- **Celular** (`PreferredInput == Touch`):
  - menos níveis, ramos e arcos;
  - sem luzes extras;
  - sem sombra.
- **Acessibilidade:** `GuiService.ReducedMotionEnabled` desliga o flash de tela e o tremor.
- **Camera shake:** "trauma²" com desfazer e reaplicar em volta da câmera. Virou o
  `scripts/roblox/CameraShake.luau`.

## O que melhorar

- **Chão:** o impacto não mexe no chão, só tem partículas de onda e fissura. A
  `Superficie.cratera` + `rachaduras` daria o peso que falta (ver `superficie.md`).
- **Antecipação:** não há quadro de contraste antes do golpe (o vídeo de referência usa
  um quadro vazio ou escuro antes do clarão).
- **Silhueta:** a onda de choque é uma esfera ForceField uniforme. Uma malha de anel com
  textura (`malhas_vfx.py`) lê melhor de cima.
- **Configuração:** o módulo mistura configuração de partículas em atributos com outra em
  Config. Um lugar só seria mais fácil de ajustar.
- **Medição:** não havia medição registrada (instâncias e ms). Rode
  `medir_desempenho.luau` antes de aprovar.

## O que a skill ainda não tinha e agora tem

- Camera shake reutilizável: `CameraShake.luau`.
- Estrutura em fases com um relógio só: anotada em `receitas.md` como padrão para efeitos
  longos.
- Regra de flash: brilho atenuado pela distância da câmera e limite de 3 flashes por
  segundo.
