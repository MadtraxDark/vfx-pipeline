# Fundamentos de VFX em tempo real

Situação: teoria geral de computação gráfica, salvo onde há link.

## Mistura (blending)
| Modo | Resultado | Uso | No Roblox |
|---|---|---|---|
| Alfa | cobre o fundo conforme o alfa | fumaça, detritos | `LightEmission = 0` |
| Aditivo | soma luz; preto some | fogo, faísca, magia | `LightEmission = 1` |

Valores intermediários misturam os dois
([guia](https://create.roblox.com/docs/effects/particle-emitters)). Aditivo satura para
branco quando se acumula e desaparece sobre fundo claro. `LightInfluence` define quanto a
luz do ambiente afeta a cor: perto de 0 para o que emite luz, perto de 1 para fumaça e pó.
`Brightness` escala a luz emitida quando `LightInfluence` é 0.

**Alfa direto x premultiplicado.** No direto, o RGB guarda a cor cheia e o alfa a cobertura.
No premultiplicado, o RGB já vem multiplicado pelo alfa. Os scripts deste repositório
gravam alfa **direto**: `flipbook_do_atlas.py` divide a cor pelo alfa antes de salvar.
Pixel transparente com RGB preto causa franja escura na filtragem; por isso as texturas de
máscara saem brancas com a forma no alfa.

## Overdraw
Cada camada transparente redesenha os mesmos pixels. O custo cresce com **área na tela x
número de camadas**, e pixel totalmente transparente dentro do quad também custa. Recorte
a textura justa e evite quads enormes perto da câmera.

## Textura e memória
Conta teórica sem compressão (RGBA8, 4 bytes por pixel; mipmaps somam cerca de 1/3):

| Lado | Base | Com mipmaps |
|---|---|---|
| 128 | 64 KB | ~85 KB |
| 256 | 256 KB | ~341 KB |
| 512 | 1 MB | ~1,3 MB |
| 1024 | 4 MB | ~5,3 MB |

A engine pode comprimir e reduzir; o que vale é a proporção: dobrar o lado quadruplica.

## Flipbook
Sequência de quadros numa só textura
([guia](https://create.roblox.com/docs/effects/particle-emitters), `lido em fonte`).

| `FlipbookLayout` | Quadros | Pixels por quadro em 1024 |
|---|---|---|
| `Grid2x2` | 4 | 512 |
| `Grid4x4` | 16 | 256 |
| `Grid8x8` | 64 | 128 |
| `Custom` | `FlipbookSizeX` x `FlipbookSizeY` | depende da grade |

- `FlipbookMode`: `Loop`, `OneShot`, `PingPong`, `Random`. `FlipbookFramerate` até 30.
- `FlipbookStartRandom` começa cada partícula num quadro; com taxa 0, vira sorteio de
  variantes estáticas (bom para detritos).
- Deixe margem transparente entre quadros para o vizinho não vazar nos mipmaps.
- `OneShot` distribui os quadros pela vida da partícula: bom para explosão.
- A textura deve ser múltiplo exato da grade.
- **Spritesheet x flipbook:** flipbook é uma sequência tocada em ordem; spritesheet é
  qualquer arranjo de variantes na mesma textura. O olho acha padrão repetido e a ilusão
  quebra: com 1 quadro todas as partículas parecem clones, com 4 variantes
  (`FlipbookStartRandom`, taxa 0) a nuvem já parece orgânica
  ([aula VFX Apprentice](https://www.youtube.com/watch?v=ZG_RUL9egl4), `lido em fonte`).

## Ruído, distorção e erosão
- **Value noise:** valores aleatórios numa grade, interpolados com `f*f*(3-2*f)`.
- **fbm:** soma de ruídos, dobrando a frequência e reduzindo a amplitude pela metade.
- **Tileável:** usar o índice da célula módulo o período (`fmod`), como em
  `gerar_texturas.py`. Períodos inteiros em todas as oitavas.
- **Celular (Worley):** distância até pontos aleatórios; `d2 - d1` desenha rachaduras.
- **Coordenadas polares** (ângulo, raio): anéis e estouros radiais.
- **Warp:** desloca a leitura da textura por um vetor tirado de outra: `uv + (rg - 0,5) * força`.
- **Erosão:** sobe um limiar e o alfa abaixo dele some: `saturate((a - e) / (1 - e))`.

## Cor
- Textura de cor é sRGB; máscara e vetor são dados lineares.
- Tonemap `1 - exp(-x*k)` comprime valores HDR para 0 a 1 sem corte duro.
- Textura em branco e cinza + `Color` no emissor reaproveita um asset em várias paletas.

## Técnicas de estúdio (Niagara, Unity, Houdini) adaptadas ao Roblox
- **Timing em quatro tempos:**
  - antecipação (200 a 500 ms, energia entrando ou sucção);
  - impacto curto (50 a 100 ms, valor extremo);
  - hold ou energia saindo (300 a 600 ms);
  - dissipação longa (1 a 3 s).
  O impacto vende mais quando é precedido por um quadro de contraste (vazio ou escuro).
- **Esconda a troca:** um clarão de 2 a 3 quadros cobre a geometria aparecendo
  (cratera, placas, malha). O olho não vê o "pop".
- **Camadas por frequência:**
  - grande: forma e silhueta, com malha ou flipbook grande;
  - médio: ondas, anéis, fumaça;
  - pequeno: faíscas, poeira, brasas.
  Cada uma tem velocidade e vida diferentes.
- **Valor antes de cor:**
  - núcleo quase branco, corpo saturado, borda escura ou fria;
  - teste a silhueta em cinza.
- **Malha com UV rolando:** um anel, cone ou cilindro aberto com textura deslizando dá
  forma 3D que partícula não dá. No Roblox, a malha vem do Blender (`malhas_vfx.py`) e o
  movimento vem de Beam `TextureSpeed` ou de Tween/troca de textura.
- **Deslocamento de vértice (vertex offset):** o shader move os vértices da malha para
  ondular água ou quebrar a forma. `lido em fonte`; no Roblox não há shader próprio, e a
  malha por `EditableMesh` não edita vértices em Play sem a opção "Allow Mesh / Image APIs"
  (ver `niagara-tecnicas.md`). Alternativa: animar a malha no Blender e usar flipbook.
- **Fratura Voronoi (Houdini, Blender Cell Fracture):**
  - no Roblox, para VFX passageiro, placas simples copiando o chão já enganam;
  - Voronoi só compensa em close de objeto quebrando.
- **Ruído e flowmap (Substance, Niagara):**
  - deformam a textura no tempo;
  - no Roblox: Warp e Detail no beta (`recursos-particulas.md`) ou flipbook pré-gerado.

