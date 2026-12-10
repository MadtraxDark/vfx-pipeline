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
- Uma pasta `VFX` em ReplicatedStorage com `Modelos/` (um Attachment por versão), um
  ModuleScript `VFX` com pool e teto de efeitos ativos, um script de cliente e um
  UnreliableRemoteEvent.
- Quantidades por atributo (`EmitCount`, `EmitCountMobile`) em vez de valores no código.
- O servidor só avisa **o quê e onde**; o cliente cria as partículas.
- UnreliableRemoteEvent: pacote acima de 1000 bytes é descartado e a entrega não é
  garantida ([doc](https://create.roblox.com/docs/reference/engine/classes/UnreliableRemoteEvent),
  `lido em fonte`). Serve para efeito cosmético, nunca para dano ou item.
- Pré-carregue texturas de impacto com `ContentProvider:PreloadAsync` para o primeiro
  efeito não sair em branco.

### Exemplo de módulo com pool (não executado)
Atende o contrato de `scripts/roblox/medir_desempenho.luau`. `escala` fica sem uso:
`Size` é NumberSequence e precisaria ser recalculado por emissor.

```lua
--!strict
local UserInputService = game:GetService("UserInputService")
local MODELOS = script.Parent:WaitForChild("Modelos")
local TETO = 24
local NOMES: { [string]: string } = { V1 = "Efeito", V2 = "Efeito_V2" }

local livres: { [string]: { Attachment } } = {}
local ativos = 0
local ancora: Part? = nil

local function pegarAncora(): Part
	if ancora and ancora.Parent then
		return ancora
	end
	local p = Instance.new("Part")
	p.Name = "VFX_Ancora"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
	p.Transparency, p.Size, p.CFrame = 1, Vector3.one, CFrame.identity
	p.Parent = workspace
	ancora = p
	return p
end

local VFX = {}

function VFX.Impacto(posicao: Vector3, escala: number, versao: string?)
	if ativos >= TETO then
		return -- melhor perder um efeito que perder quadros
	end
	local nome = NOMES[versao or "V2"]
	local lista = livres[nome] or {}
	livres[nome] = lista
	local a = table.remove(lista) or (MODELOS:FindFirstChild(nome) :: Attachment):Clone()
	a.Position = posicao -- a ancora fica na origem
	a.Parent = pegarAncora()
	ativos += 1

	local atributo = if UserInputService.TouchEnabled then "EmitCountMobile" else "EmitCount"
	local vida = 0
	for _, e in a:GetChildren() do
		if e:IsA("ParticleEmitter") then
			e:Emit((e:GetAttribute(atributo) or 1) :: number)
			vida = math.max(vida, e.Lifetime.Max)
		end
	end

	task.delay(vida, function()
		ativos -= 1
		a.Parent = nil
		table.insert(lista, a)
	end)
end

return VFX
```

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

## Medir
`scripts/roblox/medir_desempenho.luau` (Client): ~30 impactos por segundo, lê FPS,
`Stats.RenderGPUFrameTime` e `RenderCPUFrameTime`. A
[doc de Stats](https://create.roblox.com/docs/reference/engine/classes/Stats) não informa a
unidade dessas duas; o script assume segundos, então confira no
[MicroProfiler](https://create.roblox.com/docs/performance-optimization/microprofiler).
Para análise mais funda, carregue a skill `rbx-perf-profiling` do Studio.

## Níveis gráficos
`settings().Rendering.QualityLevel = Enum.QualityLevel.Level01` funciona no Play pelo MCP
(`testado`). A propriedade exige `PluginSecurity`: não funciona em script do jogo. Guarde o
valor anterior e restaure.

## Skills do Studio úteis
`rbx-perf-profiling`, `rbx-docs-search`, `rbx-permissions`, `rbx-open-cloud-usage`.
