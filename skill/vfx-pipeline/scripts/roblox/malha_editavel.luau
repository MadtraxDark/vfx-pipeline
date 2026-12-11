--!strict
-- Monta um MeshPart a partir do JSON de scripts/blender/malhas_vfx.py, sem upload.
-- Só para testar no Studio (Play ou Edit); o jogo final usa a malha enviada.
-- Uso no command bar ou execute_luau:
--   local montar = require(caminho.malha_editavel)
--   local mp = montar(game:GetService("HttpService"):JSONDecode(TEXTO_DO_JSON))
--   mp.Parent = workspace
local AssetService = game:GetService("AssetService")

export type Dados = { vertices: { { number } }, uv: { { number } }, triangulos: { { number } } }

return function(d: Dados): MeshPart
	local em = AssetService:CreateEditableMesh()
	local vs, us = {}, {}
	for i, v in d.vertices do
		vs[i] = em:AddVertex(Vector3.new(v[1], v[3], -v[2])) -- Blender Z para cima -> Y
		us[i] = em:AddUV(Vector2.new(d.uv[i][1], 1 - d.uv[i][2])) -- V do Roblox desce
	end
	for _, t in d.triangulos do
		local a, b, c = t[1] + 1, t[2] + 1, t[3] + 1 -- índices do Blender começam em 0
		em:SetFaceUVs(em:AddTriangle(vs[a], vs[b], vs[c]), { us[a], us[b], us[c] })
	end
	local mp = AssetService:CreateMeshPartAsync(Content.fromObject(em))
	em:Destroy() -- o MeshPart já guardou a malha; libera a memória do EditableMesh
	mp.Anchored, mp.CanCollide, mp.CanQuery, mp.CanTouch, mp.CastShadow = true, false, false, false, false
	return mp
end
