--!strict
-- Tremor de câmera por "trauma" (força = trauma²), só no cliente.
-- O deslocamento é desfeito antes de a câmera do jogo calcular o quadro e reaplicado
-- depois; por isso não acumula nem briga com o script de câmera.
--   local Shake = require(caminho.CameraShake)
--   Shake.impacto(posicao, 1)      -- golpe: decai em `duracao`
--   Shake.rumor(posicao, 0.2)      -- contínuo: chame a cada quadro enquanto durar
-- Respeita GuiService.ReducedMotionEnabled. Ver references/estudos/relampago.md.
local RunService = game:GetService("RunService")
local GuiService = game:GetService("GuiService")

local Shake = {}
Shake.Config = {
	Intensidade = 1, -- 0 desliga
	Rotacao = 2.6, -- graus no pico
	Deslocamento = 0.85, -- studs no pico
	Frequencia = 20,
	Duracao = 1.2, -- segundos até o trauma zerar
	ZoomFov = 7, -- graus de "soco" no campo de visão
	DistanciaPlena = 35,
	DistanciaMaxima = 200,
}
Shake.Pico = 0 -- maior força aplicada (útil em teste)

local ANTES, DEPOIS = "VFXShakeDesfaz", "VFXShakeAplica"
local trauma, escala, rumor, soco = 0, 0, 0, 0
local aplicado: CFrame? = nil
local camAplicada: Camera? = nil -- desfaz na mesma câmera, mesmo se CurrentCamera mudar
local fovAplicado = 0
local ligado = false

local function desfazer()
	local camera = camAplicada
	if camera and aplicado then
		camera.CFrame *= aplicado:Inverse()
		camera.FieldOfView -= fovAplicado
	end
	aplicado, fovAplicado, camAplicada = nil, 0, nil
end

local function parar()
	if not ligado then return end
	ligado = false
	RunService:UnbindFromRenderStep(ANTES)
	RunService:UnbindFromRenderStep(DEPOIS)
	desfazer()
end

local function aplicar(dt: number)
	local camera = workspace.CurrentCamera
	if not camera then return end
	local cfg = Shake.Config
	trauma = math.max(0, trauma - dt / cfg.Duracao)
	soco *= math.exp(-dt * 9)
	local forca = (trauma * trauma * escala + rumor) * cfg.Intensidade
	rumor *= math.exp(-dt * 10)
	if forca < 0.0005 and soco < 0.02 then
		if trauma <= 0 then parar() end
		return
	end
	Shake.Pico = math.max(Shake.Pico, forca)
	local t = os.clock() * cfg.Frequencia
	local function n(i: number): number
		return math.clamp(math.noise(t, i * 17.3) * 2, -1, 1)
	end
	local rot = math.rad(cfg.Rotacao) * forca
	local pos = cfg.Deslocamento * forca
	local cf = CFrame.new(n(1) * pos, n(2) * pos, 0) * CFrame.Angles(n(3) * rot, n(4) * rot, n(5) * rot * 1.4)
	aplicado, camAplicada = cf, camera
	fovAplicado = soco * cfg.Intensidade
	camera.CFrame *= cf
	camera.FieldOfView += fovAplicado
end

local function ligar()
	if ligado then return end
	ligado = true
	RunService:BindToRenderStep(ANTES, Enum.RenderPriority.Camera.Value - 1, desfazer)
	RunService:BindToRenderStep(DEPOIS, Enum.RenderPriority.Camera.Value + 1, aplicar)
end

local function atenuacao(origem: Vector3): number
	local camera = workspace.CurrentCamera
	if not camera then return 0 end
	local cfg = Shake.Config
	local d = (camera.CFrame.Position - origem).Magnitude
	return 1 - math.clamp((d - cfg.DistanciaPlena) / math.max(1, cfg.DistanciaMaxima - cfg.DistanciaPlena), 0, 1)
end

local function permitido(): boolean
	return Shake.Config.Intensidade > 0 and not GuiService.ReducedMotionEnabled
end

-- Golpe. forca de 0 a 1; um golpe fraco não apaga um forte em andamento.
function Shake.impacto(origem: Vector3, forca: number)
	if not permitido() then return end
	local k = atenuacao(origem) * forca
	if k <= 0 then return end
	escala = math.max(k, trauma * trauma * escala)
	trauma = 1
	soco = math.max(soco, Shake.Config.ZoomFov * k)
	ligar()
end

-- Tremor contínuo (carga, terremoto); chame a cada quadro.
function Shake.rumor(origem: Vector3, nivel: number)
	if not permitido() then return end
	rumor = nivel * atenuacao(origem)
	if rumor > 0 then ligar() end
end

return Shake
