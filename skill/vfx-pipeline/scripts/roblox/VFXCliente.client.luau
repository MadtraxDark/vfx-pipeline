--!strict
-- Script com RunContext = Client, dentro da pasta de efeitos (ReplicatedStorage).
-- Recebe "Tocar" (UnreliableRemoteEvent) do servidor e toca o efeito localmente.
local PASTA = script.Parent
local VFX = require(PASTA:WaitForChild("VFX") :: ModuleScript)
local tocar = PASTA:WaitForChild("Tocar")
assert(tocar:IsA("UnreliableRemoteEvent"), "Tocar deve ser UnreliableRemoteEvent")

tocar.OnClientEvent:Connect(function(posicao: unknown, escala: unknown, versao: unknown)
	if typeof(posicao) ~= "Vector3" then
		return
	end
	VFX.Impacto(
		posicao,
		if typeof(escala) == "number" then escala else nil,
		if typeof(versao) == "string" then versao else nil
	)
end)
