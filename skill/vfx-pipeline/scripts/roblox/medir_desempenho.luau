-- Rodar no Client, em Play, com a camera apontada para (0,300,0) (veja comparar_quadros.luau).
-- Espera um ModuleScript "VFX" com a funcao Impacto(posicao, escala, versao) e um pool interno
-- (como scripts/roblox/VFX.luau).
-- Ajuste PASTA, FUNCAO e ANCORA por projeto.
local pasta = game.ReplicatedStorage.VFX
local FUNCAO = "Impacto"
local ANCORA = "VFX_Ancora"
local RS = game:GetService("RunService")
local Stats = game:GetService("Stats")

-- Falha logo se as Stats nao puderem ser lidas, em vez de reportar 0 ms.
-- Render*FrameTime vem em segundos (testado). GPU perto de 1/FPS em todos os cenarios
-- indica espera, nao custo: confirme no MicroProfiler.
assert(pcall(function()
	return Stats.RenderGPUFrameTime + Stats.RenderCPUFrameTime
end), "nao foi possivel ler Stats.RenderGPUFrameTime/RenderCPUFrameTime")

local function medir(versao)
	local modulo = pasta.VFX:Clone() -- copia nova = pool limpo
	modulo.Parent = pasta
	local vfx = versao and require(modulo)
	local soma, gpu, cpu, n, acc, i, t = 0, 0, 0, 0, 0, 0, 0
	local con = RS.Heartbeat:Connect(function(dt) -- Heartbeat: nao segura o quadro como RenderStepped
		t += dt
		acc += dt
		if vfx then
			while acc > 1 / 30 do
				acc -= 1 / 30
				i += 1
				vfx[FUNCAO](Vector3.new((i % 6 - 2.5) * 11, 300 + ((i // 6) % 4 - 1.5) * 9, 0), 1, versao)
			end
		end
		if t > 2 then
			soma += dt
			n += 1
			gpu += Stats.RenderGPUFrameTime
			cpu += Stats.RenderCPUFrameTime
		end
	end)
	while t < 8 do task.wait() end
	con:Disconnect()
	task.wait(1.2)
	modulo:Destroy()
	local ancora = workspace:FindFirstChild(ANCORA)
	if ancora then ancora:Destroy() end
	return string.format("fps %.1f  gpu %.2f ms  cpu %.2f ms", n / soma, gpu / n * 1000, cpu / n * 1000)
end

local saida = {}
for _ = 1, 2 do
	table.insert(saida, "vazio " .. medir(nil))
	table.insert(saida, "V1 " .. medir("V1"))
	table.insert(saida, "V2 " .. medir("V2"))
end
return table.concat(saida, "\n")
