# Roblox Studio: envio, montagem e teste

IDs e estrutura de cada jogo: veja `projetos/`. O `studio_id` muda a cada reinício.

## Enviar imagens
- `upload_image` só aceita http/https. Sirva os arquivos em `127.0.0.1:8765` de dentro
  da Unreal (`scripts/unreal/servir_texturas.py`, fecha sozinho em 3 min) e chame
  `upload_image` com `http://127.0.0.1:8765/VFX_nome.png`.
- Vai para a conta pessoal de quem está logado, não para o grupo. Avise sempre.
- `open_cloud_invoke POST /assets/v1/assets` retornou 403 "User not authenticated"
  mesmo com escopos concedidos (`testado`). Não contorne permissões.

Fora do MCP, a [Assets API](https://create.roblox.com/docs/cloud/guides/usage-assets)
(`lido em fonte`):
- Escopos: `asset:read` e `asset:write`.
- Aceita criar asset de grupo (informe o grupo no `creationContext`).
- Imagem `.png`, `.jpeg`, `.bmp` ou `.tga`, menor que 8000x8000, até 20 MB por chamada.
- O asset passa por moderação antes de aparecer no jogo publicado e nasce privado
  ([visão geral](https://create.roblox.com/docs/projects/assets)).

## Estrutura recomendada
Uma pasta `VFX` em ReplicatedStorage com:
- `Modelos/`: um Attachment por versão (`Efeito`, `Efeito_V2`), emissores com `Enabled = false`;
- `VFX` (ModuleScript): `scripts/roblox/VFX.luau`, com pool, teto, corte por distância e escala;
- `VFXCliente` (**Script com `RunContext = Client`**): `scripts/roblox/VFXCliente.client.luau`.
  Um `LocalScript` em ReplicatedStorage não executa; a alternativa é um `LocalScript` em
  StarterPlayerScripts;
- `Tocar` (UnreliableRemoteEvent).

O módulo e o fluxo servidor → cliente foram `testados` em Play (2026-12-10): teto de 24,
reuso do pool, impacto a 1000 studs ignorado, versão desconhecida cai em V1, escala 2
dobra `Size` e `Speed`.

Regras:
- Quantidades por atributo (`EmitCount`, `EmitCountMobile`) em vez de valores no código.
- O servidor só avisa **o quê e onde**; o cliente cria as partículas.
- UnreliableRemoteEvent: pacote acima de 1000 bytes é descartado e a entrega não é
  garantida ([doc](https://create.roblox.com/docs/reference/engine/classes/UnreliableRemoteEvent),
  `lido em fonte`). Serve para efeito cosmético, nunca para dano ou item.
- Pré-carregue texturas de impacto com `ContentProvider:PreloadAsync` para o primeiro
  efeito não sair em branco.

- Celular: `UserInputService.PreferredInput == Enum.PreferredInput.Touch`. `TouchEnabled`
  é verdadeiro em notebook com tela de toque.
- Guarde emissores e valores-base ao clonar; não chame `GetChildren()` a cada impacto.

### Disparo pelo servidor
O servidor chama `Tocar:FireAllClients(posicao, escala, versao)`. Se o **cliente** puder
pedir um efeito (tiro do próprio jogador, por exemplo), valide no servidor antes de repassar:

```lua
-- Servidor. Pedir: RemoteEvent que o cliente dispara.
local ultimo: { [Player]: number } = {}
Pedir.OnServerEvent:Connect(function(jogador: Player, posicao: unknown)
	if typeof(posicao) ~= "Vector3" or posicao ~= posicao then return end -- tipo e NaN
	local agora = os.clock()
	if agora - (ultimo[jogador] or 0) < 0.05 then return end -- no maximo 20 por segundo
	local raiz = jogador.Character and jogador.Character:FindFirstChild("HumanoidRootPart")
	if not (raiz and raiz:IsA("BasePart")) or (raiz.Position - posicao).Magnitude > 100 then return end
	ultimo[jogador] = agora
	Tocar:FireAllClients(posicao)
end)
Players.PlayerRemoving:Connect(function(jogador) ultimo[jogador] = nil end)
```

`posicao ~= posicao` detecta NaN: um Vector3 com NaN tem `Magnitude > 100` falso e passaria
na checagem de distância (`testado`).

## Testar visualmente
**No Edit** (rápido, pouco confiável):
- Partículas só simulam se visíveis. Crie `workspace.VFX_TESTE` com um quadro escuro
  no alto (y 300) e apague depois.
- Câmera lenta com `TimeScale = 0.04` permite capturar em vários instantes
  (`TimeScale` vai de 0 a 1; 0 congela).
- Alguns flipbooks travaram no primeiro quadro, sem padrão. No Play funcionaram.

**No Play** (use para decidir):
- A câmera do jogo sobrescreve a sua: use `BindToRenderStep` com prioridade
  `Enum.RenderPriority.Last.Value + 50`.
- `scripts/roblox/comparar_quadros.luau` congela original, nova e nova sem beta em 5 idades.
- `ParticleEmitter:FastForward` não é permitido ao plugin.
- Alterações no Client se perdem ao parar. Repita no Edit.

Teste também sobre fundo claro e escuro: efeito aditivo some em céu claro.

## Testar textura sem upload (`testado` no Studio 0.750)
Upload é permanente. Antes dele, copie os PNGs para uma subpasta de
`%LOCALAPPDATA%\Roblox\Versions\version-...\content\` (a versão que tem
`RobloxStudioBeta.exe`) e use `rbxasset://SUBPASTA/arquivo.png` em `Texture`,
`DetailContent` e `WarpContent`. Só existe naquele PC: apague a subpasta depois e nunca
grave esse caminho no place.
- Teste em Play, no datamodel Client: nada persiste.
- Se o jogo controla a câmera, fixe a sua com `BindToRenderStep` em prioridade acima de
  `Last`; atribuir `CurrentCamera.CFrame` uma vez é sobrescrito.
- `Lifetime` longo, `Speed` 0 e `Emit(1)` congelam a partícula para a captura.

## Medir
`scripts/roblox/medir_desempenho.luau` (Client): ~30 impactos por segundo, lê FPS,
`Stats.RenderGPUFrameTime` e `RenderCPUFrameTime`.
- Unidade: segundos (`testado`: CPU de render 0,0029 com quadro de 0,0167). A
  [doc de Stats](https://create.roblox.com/docs/reference/engine/classes/Stats) não informa.
- Se o tempo de GPU ficar perto de `1/FPS` (17 ms a 60 FPS) em todos os cenários, inclusive
  o vazio, ele está medindo espera, não custo. Aconteceu em 2026-12-10; numa medição
  anterior o vazio deu 0,4 ms. Compare só dentro da mesma rodada e confirme no
  [MicroProfiler](https://create.roblox.com/docs/performance-optimization/microprofiler)
  (Ctrl+F6), onde o módulo aparece como `VFX.Impacto`.
- Vazamento do pool: em F9 > Memory, `LuaHeap` ou `Instances` subindo com o jogo parado.
- Depois do teste, leia `get_console_output` e relate erros e avisos novos.

Para análise mais funda, carregue a skill `rbx-perf-profiling` do Studio.

## Níveis gráficos
`settings().Rendering.QualityLevel = Enum.QualityLevel.Level01` funciona no Play pelo MCP
(`testado`). A propriedade exige `PluginSecurity`: não funciona em script do jogo. Guarde o
valor anterior e restaure.

## Skills do Studio úteis
`rbx-perf-profiling`, `rbx-docs-search`, `rbx-permissions`, `rbx-open-cloud-usage`.
