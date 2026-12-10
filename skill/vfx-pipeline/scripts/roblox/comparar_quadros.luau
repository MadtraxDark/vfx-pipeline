-- Rodar no Client, em Play. Linhas: original, nova, nova sem recursos beta. Colunas: 5 idades.
-- Depois capture a tela. Ao terminar: UnbindFromRenderStep("VFX_CAM") e destrua workspace.VFX_TESTE.
-- ajuste por projeto: pasta dos modelos (Attachment ou Part com emissores) e nomes
local MODELOS = game.ReplicatedStorage.VFX.Modelos
local ORIGINAL, NOVA = "Efeito", "Efeito_V2"
local RS = game:GetService("RunService")
RS:UnbindFromRenderStep("VFX_CAM")
RS:BindToRenderStep("VFX_CAM", Enum.RenderPriority.Last.Value + 50, function()
	local c = workspace.CurrentCamera
	c.CameraType = Enum.CameraType.Scriptable
	c.CFrame = CFrame.lookAt(Vector3.new(0, 300, 40), Vector3.new(0, 300, 0))
	c.FieldOfView = 70
end)
local old = workspace:FindFirstChild("VFX_TESTE")
if old then old:Destroy() end
local f = Instance.new("Folder")
f.Name = "VFX_TESTE"
f.Parent = workspace
local fundo = Instance.new("Part")
fundo.Anchored = true
fundo.Size = Vector3.new(90, 40, 1)
fundo.Position = Vector3.new(0, 300, -8)
fundo.Color = Color3.fromRGB(45, 48, 55)
fundo.Material = Enum.Material.SmoothPlastic
fundo.Parent = f

local idades = { 0.04, 0.10, 0.18, 0.28, 0.45 }
local linhas = { { ORIGINAL }, { NOVA }, { NOVA, true } }
local colunas = {}
for i = 1, #idades do
	colunas[i] = {}
	for linha, spec in linhas do
		local p = Instance.new("Part")
		p.Anchored, p.Transparency, p.Size = true, 1, Vector3.one
		p.Position = Vector3.new((i - 3) * 13, ({ 310, 300, 290 })[linha], 0)
		p.Parent = f
		local a = MODELOS[spec[1]]:Clone()
		a.Parent = p
		for _, e in a:GetChildren() do
			if e:IsA("ParticleEmitter") then
				table.insert(colunas[i], e)
				if spec[2] then
					e.DetailEnabled = false
					e.WarpEnabled = false
					e.AlphaErosion = NumberSequence.new(0)
				end
			end
		end
	end
end
task.wait(1.5)
local k = 0.1 -- camera lenta
for _, c in colunas do
	for _, e in c do
		e.TimeScale = k
		e:Emit(e:GetAttribute("EmitCount") or 1)
	end
end
local t0 = os.clock()
for i, idade in idades do
	while os.clock() - t0 < idade / k do task.wait() end
	for _, e in colunas[i] do e.TimeScale = 0 end
end
return "congelado"
