--!strict
-- ModuleScript "VFX" na pasta de efeitos (ReplicatedStorage). Roda no cliente.
-- Uso: VFX.Impacto(posicao, escala?, versao?). Pool por versao, teto de ativos e corte por distancia.
-- Ajuste por projeto: NOMES (Attachments em Modelos/), TETO e DISTANCIA_MAX.
local UserInputService = game:GetService("UserInputService")

local PASTA = script.Parent
local MODELOS = PASTA:WaitForChild("Modelos")
local TETO = 24 -- impactos simultaneos
local DISTANCIA_MAX = 250 -- studs a partir da camera
local NOMES: { [string]: string } = { V1 = "Efeito", V2 = "Efeito_V2" }

type Base = { size: NumberSequence, speed: NumberRange }
type Item = { att: Attachment, base: { [ParticleEmitter]: Base }, vida: number, escala: number }

local livres: { [string]: { Item } } = {}
local ativos = 0
local ancora: Part? = nil

local function pegarAncora(): Part
	if ancora and ancora.Parent then
		return ancora
	end
	local p = Instance.new("Part")
	p.Name = "VFX_Ancora"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
	p.CastShadow, p.Transparency, p.Size, p.CFrame = false, 1, Vector3.one, CFrame.identity
	p.Parent = workspace
	ancora = p
	return p
end

-- guarda os emissores e os valores-base uma vez, ao clonar
local function criar(nome: string): Item
	local modelo = MODELOS:FindFirstChild(nome)
	assert(modelo and modelo:IsA("Attachment"), "modelo de VFX nao encontrado: " .. nome)
	local att = modelo:Clone()
	local base: { [ParticleEmitter]: Base } = {}
	local vida = 0
	for _, e in att:GetChildren() do
		if e:IsA("ParticleEmitter") then
			base[e] = { size = e.Size, speed = e.Speed }
			vida = math.max(vida, e.Lifetime.Max)
		end
	end
	return { att = att, base = base, vida = vida, escala = 1 }
end

local function escalar(seq: NumberSequence, k: number): NumberSequence
	local pontos = table.create(#seq.Keypoints)
	for i, p in seq.Keypoints do
		pontos[i] = NumberSequenceKeypoint.new(p.Time, p.Value * k, p.Envelope * k)
	end
	return NumberSequence.new(pontos)
end

local VFX = {}

function VFX.Impacto(posicao: Vector3, escala: number?, versao: string?)
	local camera = workspace.CurrentCamera
	if camera and (camera.CFrame.Position - posicao).Magnitude > DISTANCIA_MAX then
		return
	end
	if ativos >= TETO then
		return -- melhor perder um efeito que perder quadros
	end
	debug.profilebegin("VFX.Impacto")
	local nome = NOMES[versao or "V2"] or NOMES.V1
	local lista = livres[nome]
	if not lista then
		lista = {}
		livres[nome] = lista
	end
	local item = table.remove(lista) or criar(nome)
	ativos += 1
	item.att.Position = posicao -- a ancora fica na origem
	item.att.Parent = pegarAncora()

	local k = escala or 1
	local celular = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	for e, b in item.base do
		if k ~= item.escala then
			e.Size = escalar(b.size, k)
			e.Speed = NumberRange.new(b.speed.Min * k, b.speed.Max * k)
		end
		local qtd = (celular and e:GetAttribute("EmitCountMobile")) or e:GetAttribute("EmitCount")
		e:Emit(if typeof(qtd) == "number" then qtd else 1)
	end
	item.escala = k
	debug.profileend()

	task.delay(item.vida, function()
		ativos -= 1
		item.att.Parent = nil
		table.insert(lista, item)
	end)
end

return VFX
