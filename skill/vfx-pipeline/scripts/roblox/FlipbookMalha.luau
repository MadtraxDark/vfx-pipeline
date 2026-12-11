--!strict
-- Flipbook em malha ou Part: troca a imagem a cada quadro (ver references/blender.md).
-- MeshPart: troca TextureID (a UV da malha manda). Part: um Decal por face pedida.
-- Os quadros são imagens separadas; corte a spritesheet com scripts/pos/cortar_atlas.py.
--   local Flip = require(caminho.FlipbookMalha)
--   local parar = Flip.tocar(onda, { "rbxassetid://1", "rbxassetid://2", ... }, { fps = 24 })
-- opcoes: fps 24, laco false, faces { Enum.NormalId.Top } (só Part), fim (função ao acabar).
-- Devolve parar(). Sem laço, para sozinho depois do último quadro. Parar remove os
-- Decals ou devolve a TextureID original: esconda a malha antes (fade ou Transparency).
local RunService = game:GetService("RunService")
local ContentProvider = game:GetService("ContentProvider")

local Flip = {}
local carregadas: { [string]: boolean } = {}
local tocando: { [BasePart]: () -> () } = {} -- um flipbook por alvo, senão a textura original se perde

-- Baixa os quadros antes, senão os primeiros ciclos piscam vazios.
function Flip.preparar(quadros: { string })
	local faltam = {}
	for _, q in quadros do
		if not carregadas[q] then
			carregadas[q] = true
			table.insert(faltam, q)
		end
	end
	if #faltam > 0 then
		task.spawn(pcall, ContentProvider.PreloadAsync, ContentProvider, faltam)
	end
end

function Flip.tocar(alvo: BasePart, quadros: { string }, opcoes: { [string]: any }?): () -> ()
	assert(#quadros > 0, "flipbook sem quadros")
	local o = opcoes or {}
	local fps: number = o.fps or 24
	local laco: boolean = o.laco == true
	Flip.preparar(quadros)
	local anterior = tocando[alvo]
	if anterior then anterior() end

	local definir: (string) -> ()
	local restaurar: (() -> ())? = nil
	local decals: { Decal } = {}
	if alvo:IsA("MeshPart") then
		assert(not alvo:FindFirstChildOfClass("SurfaceAppearance"), "SurfaceAppearance ignora TextureID")
		local original = alvo.TextureID
		definir = function(img) alvo.TextureID = img end
		restaurar = function() alvo.TextureID = original end
	else
		for _, face in o.faces or { Enum.NormalId.Top } do
			local d = Instance.new("Decal")
			d.Name = "VFX_Flipbook"
			d.Face = face
			d.Parent = alvo
			table.insert(decals, d)
		end
		definir = function(img) for _, d in decals do d.Texture = img end end
	end

	local inicio = os.clock()
	local atual = 0
	local con: RBXScriptConnection
	local function parar()
		if not con.Connected then return end
		con:Disconnect()
		if tocando[alvo] == parar then tocando[alvo] = nil end
		for _, d in decals do d:Destroy() end
		if restaurar then restaurar() end
	end
	local function passo()
		if not alvo:IsDescendantOf(game) then parar() return end
		local k = math.floor((os.clock() - inicio) * fps)
		if k >= #quadros and not laco then
			parar()
			if o.fim then o.fim() end
			return
		end
		k = k % #quadros + 1
		if k ~= atual then
			atual = k
			definir(quadros[k])
		end
	end
	con = RunService.Heartbeat:Connect(passo)
	tocando[alvo] = parar
	passo()
	return parar
end

return Flip
