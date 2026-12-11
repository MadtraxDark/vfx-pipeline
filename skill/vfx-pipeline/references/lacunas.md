# Lacunas: o que a skill ainda não faz bem

Cada vídeo de referência analisado acrescenta ou fecha linhas daqui. Prioridade:
- A: aparece em muitos golpes;
- B: dá um salto de qualidade;
- C: nicho.

| Capacidade | Vista em | Prioridade | Situação |
|---|---|---|---|
| Analisar vídeo quadro a quadro (folhas, curva de energia) | todos | A | **feito**: `scripts/analise/quadros.py` |
| Cratera de placas que copiam o chão + frestas + detritos | Wind 13 s, 18 s | A | **feito**: `Superficie.luau`, nota 2 (falta clarão integrado e feixes saindo das frestas) |
| Camera shake reutilizável | relâmpago | A | **feito**: `CameraShake.luau` |
| Placas gigantes de pé (rasgo em linha, não em círculo) | Wind 44 s, 51 s | A | aberto: precisa de uma `Superficie.rasgo(origem, direcao)` com placas grandes ao longo da linha |
| Coluna de cilindro aberto com textura em degradê vertical | Wind 13,3 s, 31 s, 35 s | A | aberto: falta a forma `coluna` em `malhas_vfx.py` |
| Feixes saindo das frestas (Beams verticais de vida curta) | Wind 13,8 s | B | aberto |
| Malha de crescente com textura | Wind 50 s | B | aberto: falta a forma em `malhas_vfx.py` |
| Trails em espiral (tornado) | Wind 21–26 s | B | aberto: attachments girando num Model |
| Transição de tom de cena com volta garantida | VFX PRo, relâmpago | B | **feito**: `Ajustes.tela` (testado em Play) |
| Curva para NumberSequence (editor de curva) | Qwinkle | A | **feito**: `Ajustes.sequencia` (testado em Play) |
| Escalar efeito inteiro (tamanho e tempo) | Qwinkle | A | **feito**: `Ajustes.escalar` (testado em Play) |
| Textura animada em malha | Qwinkle, Wind 13,3 s | A | **feito**: `FlipbookMalha.luau` + `cortar_atlas.py` (testado em Play) |
| Biblioteca de texturas do plugin VFX Studio (IDs prontos, flipbooks) | usuário | A | **feito (leitura e uso)**: `biblioteca-vfxstudio.md`; leitura em lote não testada |
| Hit stop e quadro de clarão no impacto | Niagara/GDC | A | aberto: `niagara-tecnicas.md`, plano item 1 |
| Onda de choque animada (Tween) testada em Play | `receitas.md` | A | aberto: só o visual parado foi testado |
| Malha procedural com alfa por vértice | Niagara color ramp | B | bloqueado: exige "Allow Mesh / Image APIs" em Play |
| Eventos de partícula (ao bater, nascer ou morrer dispara outro efeito) | Qwinkle | B | aberto: ParticleEmitter não avisa; exige partícula de Part/malha com script |
| Seguir objeto com escolha do que herda (posição, giro) | Qwinkle | B | aberto |
| Distorção de ar | Qwinkle | B | aberto: no Roblox só Glass/refração fraca; investigar |
| Corda balançando | Qwinkle | C | aberto: RopeConstraint + Beam? |
| Variações de paleta (girar matiz, sortear) | Qwinkle | C | aberto |
| Chão espelhado ou reflexo | VFX PRo 6–11 s | C | aberto: sem suporte nativo; investigar cópia invertida |
| Anel com marcas (UI no mundo) | VFX PRo 11–17 s | C | aberto: SurfaceGui em malha de anel? |
| Respingo escuro (partículas pesadas com gravidade) | Wind 46 s | C | aberto |
| Deformação real (EditableMesh ou Terrain) | — | C | avaliado e **não adotado** para VFX (`superficie.md`) |
