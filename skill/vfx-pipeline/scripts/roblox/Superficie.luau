--!strict
-- Cratera, rachaduras e detritos no chão, só no cliente (ver references/superficie.md).
-- Técnica: placas de verdade (Parts) que copiam o chão por raycast, inclusive a
-- Texture da face de cima com o deslocamento alinhado ao mundo; um fundo escuro
-- faz as frestas parecerem buracos. Surgem em poucos quadros (esconda com clarão)
-- e somem afundando.
--   local Superficie = require(caminho.Superficie)
--   Superficie.cratera(posicao, { raio = 14 })
--   Superficie.rachaduras(posicao, { linhas = 9, comprimento = 30 })
--   Superficie.detritos(posicao, { quantidade = 14 })
local TweenService = game:GetService("TweenService")
local Players = game:GetService("Players")

local Superficie = {}
Superficie.MaxPecas = 400 -- teto de Parts vivas somadas
Superficie.Vivas = 0

local pasta: Folder
local function novaPasta()
	pasta = Instance.new("Folder")
	pasta.Name = "VFX_Superficie"
	pasta.Parent = workspace
end
novaPasta()
local livres: { Part } = {}
-- peças destruídas por fora (ClearAllChildren, troca de mapa) não voltam ao pool
local mortas: { [Part]: boolean } = setmetatable({}, { __mode = "k" }) :: any

export type Chao = {
	posicao: Vector3,
	normal: Vector3,
	parte: BasePart?,
	material: Enum.Material,
	variante: string,
	cor: Color3,
	texturas: { Texture },
}

local function opcao<T>(o: { [string]: any }?, nome: string, padrao: T): T
	local v = o and o[nome]
	if v == nil then return padrao end
	return v
end

-- Lê o chão sob `posicao`. Ignora personagens e as próprias peças.
function Superficie.lerChao(posicao: Vector3, ignorar: { Instance }?): Chao?
	local lista: { Instance } = { pasta }
	for _, p in Players:GetPlayers() do
		if p.Character then table.insert(lista, p.Character) end
	end
	for _, i in ignorar or {} do table.insert(lista, i) end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = lista
	params.IgnoreWater = true
	local hit = workspace:Raycast(posicao + Vector3.new(0, 4, 0), Vector3.new(0, -40, 0), params)
	if not hit then return nil end
	local inst = hit.Instance
	if inst:IsA("Terrain") then
		return {
			posicao = hit.Position, normal = hit.Normal, parte = nil, material = hit.Material, variante = "",
			cor = inst:GetMaterialColor(hit.Material), texturas = {},
		}
	end
	local parte = inst :: BasePart
	local texturas = {}
	for _, t in parte:GetChildren() do
		if t:IsA("Texture") and t.Face == Enum.NormalId.Top then table.insert(texturas, t) end
	end
	return {
		posicao = hit.Position, normal = hit.Normal, parte = parte, material = parte.Material,
		variante = parte.MaterialVariant, cor = parte.Color, texturas = texturas,
	}
end

local function pegar(): Part?
	if Superficie.Vivas >= Superficie.MaxPecas then return nil end
	if not pasta.Parent then novaPasta() end -- limpeza de mapa levou a pasta
	Superficie.Vivas += 1
	while #livres > 0 do
		local p = table.remove(livres) :: Part
		if not mortas[p] then return p end
	end
	local n = Instance.new("Part")
	n.Destroying:Once(function() mortas[n] = true end)
	n.Anchored = true
	n.CanCollide, n.CanQuery, n.CanTouch = false, false, false
	n.TopSurface, n.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	return n
end

local function devolver(p: Part)
	Superficie.Vivas -= 1
	if mortas[p] then return end
	p.Parent = nil
	for _, c in p:GetChildren() do c:Destroy() end
	p.Anchored = true
	p.Transparency = 0
	p.MaterialVariant = ""
	table.insert(livres, p)
end

-- Copia o visual do chão; Textures da face de cima continuam o padrão do chão
-- (alinhado no eixo da placa; placas giradas giram o padrão junto).
local function vestir(p: Part, c: Chao, escurecer: number)
	p.Material = c.material
	p.MaterialVariant = c.variante
	p.Color = c.cor:Lerp(Color3.new(), escurecer)
	local base = c.parte
	if not base then return end
	local cantoBase = base.CFrame:PointToWorldSpace(Vector3.new(-base.Size.X, base.Size.Y, -base.Size.Z) / 2)
	local canto = p.CFrame:PointToWorldSpace(Vector3.new(-p.Size.X, p.Size.Y, -p.Size.Z) / 2)
	local d = canto - cantoBase
	for _, t in c.texturas do
		local n = t:Clone()
		if not n then continue end -- Archivable = false
		n.OffsetStudsU = t.OffsetStudsU + d:Dot(p.CFrame.RightVector)
		n.OffsetStudsV = t.OffsetStudsV + d:Dot(p.CFrame.LookVector)
		n.Parent = p
	end
end

local function sumir(pecas: { Part }, espera: number, duracao: number, afundar: number)
	task.delay(espera, function()
		for _, p in pecas do
			if p.Parent then
				TweenService:Create(p, TweenInfo.new(duracao, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
					CFrame = p.CFrame - Vector3.new(0, afundar, 0),
				}):Play()
			end
		end
		task.delay(duracao + 0.05, function()
			for _, p in pecas do devolver(p) end
		end)
	end)
end

-- Anel de placas inclinadas (borda externa para cima) sobre um fundo escuro.
-- opcoes: raio 12, aneis 4, largura 3.2 (studs por placa), espessura 0.7,
-- inclinacao 11 (graus), irregular 0.3 (0 = anéis certinhos), subida 0.08 s,
-- permanencia 3 s, dissipacao 1.2 s, escurecer 0.15, fundo true, semente.
function Superficie.cratera(posicao: Vector3, opcoes: { [string]: any }?): { Part }
	local c = Superficie.lerChao(posicao)
	if not c then return {} end
	local rng = Random.new(opcao(opcoes, "semente", math.random(1, 1e9)))
	local raio = opcao(opcoes, "raio", 12)
	local aneis = opcao(opcoes, "aneis", 4)
	local largura = opcao(opcoes, "largura", 3.2)
	local espessura = opcao(opcoes, "espessura", 0.7)
	local inclinacao = math.rad(opcao(opcoes, "inclinacao", 11))
	local subida = opcao(opcoes, "subida", 0.08)
	local escurecer = opcao(opcoes, "escurecer", 0.15)
	local irregular = opcao(opcoes, "irregular", 0.3)
	local base = CFrame.lookAt(c.posicao, c.posicao + c.normal:Cross(Vector3.xAxis).Unit, c.normal)
	if c.normal:Cross(Vector3.xAxis).Magnitude < 1e-3 then base = CFrame.new(c.posicao) end
	local pecas: { Part } = {}

	if opcao(opcoes, "fundo", true) then
		local f = pegar()
		if f then
			f.Shape = Enum.PartType.Cylinder
			-- termina na borda interna do anel de fora: as falhas dele mostram o chão, não o disco
			local d = raio * 2 * (aneis - 1) / aneis
			f.Size = Vector3.new(0.1, d, d)
			f.CFrame = base * CFrame.new(0, 0.06, 0) * CFrame.Angles(0, 0, math.pi / 2)
			f.Material = Enum.Material.SmoothPlastic
			f.Color = c.cor:Lerp(Color3.new(), 0.85)
			f.CastShadow = false
			f.Parent = pasta
			table.insert(pecas, f)
		end
	end

	for i = 1, aneis do
		local r = raio * (i - 0.5) / aneis
		local profundidade = raio / aneis * 1.05
		local n = math.max(5, math.floor(2 * math.pi * r / largura + 0.5))
		local fase = rng:NextNumber(0, 2 * math.pi)
		local k = 1 - (i - 1) / aneis * 0.55 -- anéis de fora inclinam menos
		for j = 1, n do
			-- o anel de fora tem falhas: a borda vira rachadura, não círculo
			if i == aneis and rng:NextNumber() < irregular * 0.8 then continue end
			local p = pegar()
			if not p then break end
			local a = fase + (j + rng:NextNumber(-0.18, 0.18)) * 2 * math.pi / n
			local arco = 2 * math.pi * r / n
			local rr = r + profundidade * rng:NextNumber(-irregular, irregular)
			p.Shape = Enum.PartType.Block
			p.Size = Vector3.new(arco * rng:NextNumber(0.8, 1.05), espessura, profundidade * rng:NextNumber(0.85, 1.1))
			-- Z da placa aponta para fora; girar em X levanta a borda externa
			local final = base * CFrame.Angles(0, -a, 0) * CFrame.new(0, -espessura * 0.25, -rr)
				* CFrame.Angles(inclinacao * k * rng:NextNumber(0.6, 1.3), rng:NextNumber(-1, 1) * irregular * 1.2, rng:NextNumber(-0.12, 0.12))
			p.CFrame = final
			p.CastShadow = true
			vestir(p, c, escurecer)
			p.CFrame = final * CFrame.new(0, -espessura * 1.6, 0)
			p.Parent = pasta
			TweenService:Create(p, TweenInfo.new(subida * rng:NextNumber(0.8, 1.5), Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
				CFrame = final,
			}):Play()
			table.insert(pecas, p)
		end
	end
	-- piso: o tween de subida precisa terminar antes do de afundar
	sumir(pecas, math.max(opcao(opcoes, "permanencia", 3), subida * 1.5 + 0.2), opcao(opcoes, "dissipacao", 1.2), espessura * 2 + raio * math.sin(inclinacao) * 0.5)
	return pecas
end

-- Linhas finas e escuras em zigue-zague que partem do centro e se ramificam,
-- reveladas em sequência (propagação). opcoes: linhas 8, comprimento 26,
-- segmento 3, largura 0.45, inicio 0 (raio onde começam), propagacao 0.25 s,
-- ramos 0.25 (chance), permanencia 3, dissipacao 1, semente.
function Superficie.rachaduras(posicao: Vector3, opcoes: { [string]: any }?): { Part }
	local c = Superficie.lerChao(posicao)
	if not c then return {} end
	local rng = Random.new(opcao(opcoes, "semente", math.random(1, 1e9)))
	local linhas = opcao(opcoes, "linhas", 8)
	local comprimento = opcao(opcoes, "comprimento", 26)
	local segmento = opcao(opcoes, "segmento", 3)
	local largura = opcao(opcoes, "largura", 0.45)
	local propagacao = opcao(opcoes, "propagacao", 0.25)
	local chanceRamo = opcao(opcoes, "ramos", 0.25)
	local cor = c.cor:Lerp(Color3.new(), 0.88)
	local up = c.normal
	local pecas: { Part } = {}

	local function linha(origem: Vector3, dir: Vector3, comp: number, w: number, atraso: number, nivel: number)
		local p0 = origem
		local feito = 0
		while comp - feito > 1e-3 do
			local passo = math.min(segmento * rng:NextNumber(0.6, 1.3), comp - feito)
			dir = (CFrame.fromAxisAngle(up, rng:NextNumber(-0.5, 0.5)) * dir)
			local p1 = p0 + dir * passo
			local peca = pegar()
			if not peca then return end
			local wk = w * (1 - feito / comp * 0.75)
			peca.Shape = Enum.PartType.Block
			peca.Material = Enum.Material.SmoothPlastic
			peca.Color = cor
			peca.CastShadow = false
			peca.Size = Vector3.new(wk, 0.05, (p1 - p0).Magnitude + wk * 0.5)
			peca.CFrame = CFrame.lookAt((p0 + p1) / 2 + up * 0.03, p1 + up * 0.03, up)
			peca.Transparency = 1
			peca.Parent = pasta
			table.insert(pecas, peca)
			local t = atraso + feito / comp * propagacao
			task.delay(t, function() if peca.Parent then peca.Transparency = 0 end end)
			if nivel < 2 and rng:NextNumber() < chanceRamo then
				local lado = if rng:NextNumber() < 0.5 then -1 else 1
				local d2 = CFrame.fromAxisAngle(up, lado * rng:NextNumber(0.5, 1.1)) * dir
				task.defer(linha, p1, d2, (comp - feito) * rng:NextNumber(0.3, 0.6), wk * 0.7, t, nivel + 1)
			end
			feito += passo
			p0 = p1
		end
	end

	local frente = if math.abs(up.Y) > 0.9 then Vector3.zAxis else Vector3.yAxis
	frente = (frente - up * frente:Dot(up)).Unit
	local inicio = opcao(opcoes, "inicio", 0)
	for i = 1, linhas do
		local a = (i + rng:NextNumber(-0.3, 0.3)) / linhas * 2 * math.pi
		local dir = CFrame.fromAxisAngle(up, a) * frente
		linha(c.posicao + dir * inicio, dir, comprimento * rng:NextNumber(0.55, 1), largura, 0, 0)
	end
	-- piso: ramos (até 2 níveis) e revelações atrasadas terminam antes da limpeza
	local permanencia = math.max(opcao(opcoes, "permanencia", 3), propagacao * 3 + 0.1)
	local dissipacao = opcao(opcoes, "dissipacao", 1)
	task.delay(permanencia, function()
		for _, p in pecas do
			if p.Parent then
				TweenService:Create(p, TweenInfo.new(dissipacao), { Transparency = 1 }):Play()
			end
		end
		task.delay(dissipacao + 0.05, function()
			for _, p in pecas do devolver(p) end
		end)
	end)
	return pecas
end

-- Pedaços do chão arremessados para fora (física local do cliente).
-- opcoes: quantidade 12, tamanho {0.6, 2.2}, velocidade 30, altura 45,
-- permanencia 2.5, dissipacao 1, semente.
function Superficie.detritos(posicao: Vector3, opcoes: { [string]: any }?): { Part }
	local c = Superficie.lerChao(posicao)
	if not c then return {} end
	local rng = Random.new(opcao(opcoes, "semente", math.random(1, 1e9)))
	local tamanho = opcao(opcoes, "tamanho", { 0.6, 2.2 })
	local velocidade = opcao(opcoes, "velocidade", 30)
	local altura = opcao(opcoes, "altura", 45)
	local pecas: { Part } = {}
	for _ = 1, opcao(opcoes, "quantidade", 12) do
		local p = pegar()
		if not p then break end
		local s = rng:NextNumber(tamanho[1], tamanho[2])
		p.Shape = Enum.PartType.Block
		p.Size = Vector3.new(s, s * rng:NextNumber(0.5, 1), s * rng:NextNumber(0.6, 1.2))
		p.CFrame = CFrame.new(c.posicao + c.normal * s) * CFrame.Angles(rng:NextNumber(0, 6.3), rng:NextNumber(0, 6.3), 0)
		vestir(p, c, 0.25)
		for _, t in p:GetChildren() do t:Destroy() end -- textura em cubo pequeno só polui
		p.CastShadow = true
		p.CanCollide = true
		p.Anchored = false
		p.Parent = pasta
		local a = rng:NextNumber(0, 2 * math.pi)
		p.AssemblyLinearVelocity = Vector3.new(math.cos(a), 0, math.sin(a)) * velocidade * rng:NextNumber(0.5, 1)
			+ c.normal * altura * rng:NextNumber(0.6, 1)
		p.AssemblyAngularVelocity = rng:NextUnitVector() * rng:NextNumber(5, 15)
		table.insert(pecas, p)
	end
	local permanencia = opcao(opcoes, "permanencia", 2.5)
	local dissipacao = opcao(opcoes, "dissipacao", 1)
	task.delay(permanencia, function()
		for _, p in pecas do
			if p.Parent then
				TweenService:Create(p, TweenInfo.new(dissipacao), { Size = p.Size * 0.05, Transparency = 1 }):Play()
			end
		end
		task.delay(dissipacao + 0.05, function()
			for _, p in pecas do
				p.CanCollide = false
				p.AssemblyLinearVelocity, p.AssemblyAngularVelocity = Vector3.zero, Vector3.zero
				devolver(p)
			end
		end)
	end)
	return pecas
end

return Superficie
