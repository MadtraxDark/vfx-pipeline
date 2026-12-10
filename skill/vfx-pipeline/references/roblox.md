# Roblox Studio: envio, montagem e teste

IDs e estrutura de cada jogo: veja `projetos/`. O `studio_id` muda a cada reinício.

## Enviar imagens
- `upload_image` só aceita http/https. Sirva os arquivos em `127.0.0.1:8765` de dentro
  da Unreal (`scripts/unreal/servir_texturas.py`, fecha sozinho em 3 min) e chame
  `upload_image` com `http://127.0.0.1:8765/arquivo.png`.
- Vai para a conta pessoal de quem está logado, não para o grupo. Avise sempre.
- `open_cloud_invoke POST /assets/v1/assets` retornou 403 "User not authenticated"
  mesmo com escopos concedidos. Não contorne permissões.

## Estrutura recomendada
- Uma pasta em ReplicatedStorage com `Modelos/` (um Attachment por versão), um módulo
  `VFX` com pool e teto de efeitos ativos, um script de cliente e um UnreliableRemoteEvent.
- Quantidades por atributo (`EmitCount`, `EmitCountMobile`) em vez de valores no código.

## Testar visualmente
**No Edit** (rápido, pouco confiável):
- Partículas só simulam se visíveis. Crie `workspace.VFX_TESTE` com um quadro escuro
  no alto (y 300) e apague depois.
- Câmera lenta com `TimeScale = 0.04` permite capturar em vários instantes.
- Alguns flipbooks travaram no primeiro quadro, sem padrão. No Play funcionaram.

**No Play** (use para decidir):
- A câmera do jogo sobrescreve a sua: use `BindToRenderStep` com prioridade
  `Enum.RenderPriority.Last.Value + 50`.
- `scripts/roblox/comparar_quadros.luau` congela original, nova e nova sem beta em 5 idades.
- `ParticleEmitter:FastForward` não é permitido ao plugin.
- Alterações no Client se perdem ao parar. Repita no Edit.

## Medir
`scripts/roblox/medir_desempenho.luau` (Client): ~30 impactos por segundo, lê FPS,
`Stats.RenderGPUFrameTime` e `RenderCPUFrameTime`. Para análise mais funda, carregue a
skill `rbx-perf-profiling` do Studio.

## Níveis gráficos
`settings().Rendering.QualityLevel = Enum.QualityLevel.Level01` funciona no Play.
Guarde o valor anterior e restaure.

## Skills do Studio úteis
`rbx-perf-profiling`, `rbx-docs-search`, `rbx-permissions`, `rbx-open-cloud-usage`.
