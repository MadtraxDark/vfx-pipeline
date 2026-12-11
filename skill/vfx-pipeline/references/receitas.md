# Receitas de efeitos (Roblox)

**Situação: `suposição`.** Pontos de partida não testados. Ajuste olhando no Play e promova
a `testado` (com valores finais) em `aprendizados.md`. Cores são de cada jogo.

Curvas: `início → fim` ao longo da vida. T = Transparency, S = Size em studs,
LE = LightEmission.

## Impacto (disparo único com `Emit`)
| Camada | Qtde | Vida | Movimento | Aparência |
|---|---|---|---|---|
| clarão | 1 | 0,08 | parado | S 2 → 5, T 0 → 1, LE 1, ZOffset 1 |
| anel | 1 | 0,22 | parado | S 1 → 8, T 0,1 → 1, LE 1 |
| faíscas | 8 | 0,2-0,4 | Speed 25-45, Drag 6, `VelocityParallel` | Squash positivo, S 0,6 → 0, LE 1 |
| brasas | 5 | 0,4-0,7 | Speed 5-12, Acceleration para baixo | S 0,3 → 0, LE 0,6 |
| fumaça | 1 | 0,6-0,9 | Speed 1-3 | S 2 → 6, T 0,5 → 1, LE 0, LightInfluence 1 |

Total: 16 no PC. No celular, corte faíscas e brasas até 9.

## Onda de choque com malha
Alternativa à camada "anel" quando ela precisa de volume ou inclinação. Malha `anel`
de `references/blender.md` (duas faces), `Anchored`, sem colisão nem sombra:
- `Material` `ForceField` com textura tileável, ou `Neon` sem textura;
- `TweenService`: `Size` ×1 → ×4 e `Transparency` 0,2 → 1 em 0,25 s, depois `Destroy`
  ou volta ao pool;
- giro lento em Y (o U corre em volta, então a textura parece correr).
Testado só o visual parado (ForceField e Neon); a animação é `suposição`.

## Pisão com cratera (ver `superficie.md`)
1. **Antecipação** (0 a 450 ms): poeira em anel no chão (`ShapePartial` 1), pedrinhas
   subindo e um disco translúcido no chão. Termine com 1 quadro sem efeito.
2. **Impacto** (450 a 550 ms):
   - clarão grande de 2 a 3 quadros;
   - no mesmo quadro: `Superficie.cratera`, `Superficie.rachaduras(..., { inicio = raio })`,
     `Superficie.detritos` e `CameraShake.impacto`.
3. **Energia** (550 a 1050 ms): feixes curtos verticais saindo das frestas, faíscas
   `VelocityParallel`.
4. **Dissipação** (cerca de 3 s): as placas afundam e as frestas somem.

## Efeito longo em fases (relâmpago, ultimate)
Um relógio só: `BindToRenderStep` antes da câmera, fases por tempo desde o início
(carga, golpes, resíduo). Rig reaproveitado e texturas pré-carregadas. ColorCorrection
próprio do efeito, destruído no fim. Exemplo dissecado em `estudos/relampago.md`.

## Explosão
Impacto ampliado, com o corpo em flipbook:
- bola de fogo: 3-5 partículas, flipbook `Grid4x4` `OneShot`, vida 0,5-0,7, rotação aleatória;
- fumaça escura 0,1 s depois, mais lenta e duradoura;
- detritos com `Acceleration` para baixo e `RotSpeed` variado;
- 1 `PointLight` curta, só no PC.

## Aura (contínua)
- Base: anel no chão com `VelocityPerpendicular`, `Rate` 2-3, `LockedToPart = true`.
- Corpo: filetes subindo, `Rate` 8-12, `Speed` 2-4, vida 0,8-1,2.
- Destaque: poucas centelhas, `Rate` 3.
- Transparency entra e sai (1 → 0,3 → 1) para não aparecer nem sumir de repente.
- Não cubra o rosto nem a arma do personagem.

## Fumaça
- LE 0, LightInfluence 1, ordem atrás do fogo (ZOffset negativo).
- S cresce, T sobe, `Speed` cai com `Drag`; `Rotation` 0-360 e `RotSpeed` baixo.
- Poucas partículas grandes pesam em overdraw: prefira médias.

## Rastro de projétil
- `Trail` para o caminho contínuo: `Lifetime` 0,15-0,3, `WidthScale` 1 → 0, Transparency 0 → 1.
- `ParticleEmitter` para faíscas soltas: `Rate` 20-30, vida 0,2.
- Núcleo: uma partícula presa (`LockedToPart`) ou uma Part neon pequena.

## Raio ou feixe
- `Beam` entre dois Attachments com `Segments` alto, `CurveSize0/1` e `TextureSpeed`.
- Clarão curto nas duas pontas.

## Antes de dar por pronto
Fundo claro e escuro, qualidade gráfica 1, 20+ simultâneos, sem recursos beta e distância
real de jogo.
