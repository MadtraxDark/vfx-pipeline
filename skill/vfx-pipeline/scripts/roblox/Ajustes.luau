--!strict
-- Ferramentas de ajuste de efeito, só no cliente (ver references/roblox-recursos.md).
--   local A = require(caminho.Ajustes)
--   e.Size = A.sequencia("sino", 0, 4)                    -- curva -> NumberSequence (<= 20 pontos)
--   e.Transparency = A.sequencia({ "Quad", "In" }, 0, 1, 8)
--   A.tela("ColorCorrectionEffect", { Brightness = { 0.45, 0, "Quad" } }, 0.3)  -- flash
--   A.animar(luz, { Brightness = { 8, 0, { "Expo", "Out" } } }, 0.5)
--   A.escalar(modelo, 2, 1.5)  -- 2x maior e 1,5x mais lento, emissores, beams, trails e luzes
local TweenService = game:GetService("TweenService")
local RunService = game:GetService("RunService")
local Lighting = game:GetService("Lighting")

local Ajustes = {}

-- "sino" sobe e desce; "pulso" sobe rápido e cai devagar; nome de EasingStyle ou
-- { estilo, direcao } (direção padrão Out); ou função t -> 0..1.
export type Curva = string | { string } | (number) -> number

local function avaliar(curva: Curva?, t: number): number
	if curva == nil then return t end
	if type(curva) == "function" then return curva(t) end
	if curva == "sino" then return math.sin(math.pi * t) end
	if curva == "pulso" then return math.min(1, t * 6) * (1 - t) ^ 1.5 / (5 / 6) ^ 1.5 end -- pico 1 em t=1/6
	local estilo, direcao = curva, "Out"
	if type(curva) == "table" then estilo, direcao = curva[1], curva[2] or "Out" end
	local ok, e, d = pcall(function()
		return (Enum.EasingStyle :: any)[estilo], (Enum.EasingDirection :: any)[direcao]
	end)
	assert(ok, "curva inválida: " .. tostring(estilo) .. "/" .. tostring(direcao))
	return TweenService:GetValue(t, e, d)
end

-- NumberSequence de `de` a `ate` seguindo a curva, com `pontos` amostras uniformes
-- (2 a 20, o limite do Roblox). envelope: variação aleatória por partícula.
function Ajustes.sequencia(curva: Curva?, de: number, ate: number, pontos: number?, envelope: number?): NumberSequence
	local n = math.floor(pontos or 12)
	assert(n >= 2 and n <= 20, "NumberSequence aceita de 2 a 20 pontos")
	local ks = table.create(n)
	for i = 0, n - 1 do
		local t = i / (n - 1)
		ks[i + 1] = NumberSequenceKeypoint.new(t, de + (ate - de) * avaliar(curva, t), envelope or 0)
	end
	return NumberSequence.new(ks)
end

export type Alvo = { [string]: { any } } -- Propriedade = { de, ate, curva? }

-- Anima propriedades numéricas ou Color3 por `duracao` segundos num único Heartbeat.
-- Devolve uma função que cancela. `fim` roda ao terminar; não roda ao cancelar nem se
-- a instância sair do jogo antes.
function Ajustes.animar(inst: Instance, alvo: Alvo, duracao: number, fim: (() -> ())?): () -> ()
	local obj = inst :: any
	local inicio = os.clock()
	duracao = math.max(duracao, 1e-3)
	local con: RBXScriptConnection
	local function passo()
		local t = math.clamp((os.clock() - inicio) / duracao, 0, 1)
		if not inst:IsDescendantOf(game) then con:Disconnect() return end
		for prop, v in alvo do
			local k = avaliar(v[3], t)
			local de, ate = v[1], v[2]
			obj[prop] = if typeof(de) == "Color3" then de:Lerp(ate, k) else de + (ate - de) * k
		end
		if t >= 1 then
			con:Disconnect()
			if fim then fim() end
		end
	end
	con = RunService.Heartbeat:Connect(passo)
	local ok, erro = pcall(passo) -- propriedade errada: não deixa a conexão viva errando
	if not ok then con:Disconnect() error(erro, 2) end
	return function() con:Disconnect() end
end

-- Efeito de tela temporário (ColorCorrectionEffect, BloomEffect, BlurEffect, DepthOfFieldEffect):
-- criado em Lighting, animado e destruído no fim. Não toca nos efeitos do jogo.
-- Respeita ReducedMotion apenas se o chamador decidir; flashes: no máximo 3 por segundo.
function Ajustes.tela(classe: string, alvo: Alvo, duracao: number): Instance
	local e = Instance.new(classe)
	e.Name = "VFX_Tela"
	for prop, v in alvo do (e :: any)[prop] = v[1] end
	e.Parent = Lighting
	Ajustes.animar(e, alvo, duracao, function() e:Destroy() end)
	return e
end

local function escalarSeq(seq: NumberSequence, k: number): NumberSequence
	local ks = table.create(#seq.Keypoints)
	for i, p in seq.Keypoints do
		ks[i] = NumberSequenceKeypoint.new(p.Time, p.Value * k, p.Envelope * k)
	end
	return NumberSequence.new(ks)
end

local function faixa(r: NumberRange, k: number): NumberRange
	return NumberRange.new(r.Min * k, r.Max * k)
end

-- Escala um efeito inteiro (a raiz e os descendentes) de uma vez, no lugar.
-- Não mexe em Parts/malhas (tamanho sem reposicionar sobrepõe as peças).
-- tamanho multiplica distâncias; tempo multiplica durações (2 = metade da velocidade).
-- Aplique numa cópia se precisar voltar ao original.
function Ajustes.escalar(raiz: Instance, tamanho: number, tempo: number?)
	local s, t = tamanho, tempo or 1
	assert(s > 0 and t > 0, "tamanho e tempo precisam ser maiores que 0")
	local lista = raiz:GetDescendants()
	table.insert(lista, raiz)
	for _, d in lista do
		if d:IsA("ParticleEmitter") then
			d.Size = escalarSeq(d.Size, s)
			d.Lifetime = faixa(d.Lifetime, t)
			d.Speed = faixa(d.Speed, s / t)
			d.Acceleration *= s / (t * t)
			d.Drag /= t -- Drag é taxa (1/s): mais lento = freia menos por segundo
			d.RotSpeed = faixa(d.RotSpeed, 1 / t)
			local f = d.FlipbookFramerate -- o Roblox limita a 1..30
			d.FlipbookFramerate = NumberRange.new(math.clamp(f.Min / t, 1, 30), math.clamp(f.Max / t, 1, 30))
			d.Rate /= t
		elseif d:IsA("Beam") then
			d.Width0 *= s
			d.Width1 *= s
			d.CurveSize0 *= s
			d.CurveSize1 *= s
			d.TextureLength *= s
			d.TextureSpeed /= t
		elseif d:IsA("Trail") then
			d.Lifetime = math.clamp(d.Lifetime * t, 0.01, 20)
			d.MinLength *= s
			d.MaxLength *= s
		elseif d:IsA("Light") then
			(d :: any).Range = math.min((d :: any).Range * s, 60)
		elseif d:IsA("Attachment") then
			d.Position *= s
		end
	end
end

return Ajustes
