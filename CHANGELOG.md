# Changelog

## 2026-12-11 (ideias do Qwinkle's Particles 2)
- Novo: `scripts/roblox/Ajustes.luau` (curva para NumberSequence, animar propriedades,
  efeito de tela temporário, escalar efeito inteiro).
- Novo: `scripts/roblox/FlipbookMalha.luau` (textura animada em MeshPart ou Part) e
  `scripts/pos/cortar_atlas.py` (spritesheet para quadros, com teste).
- `lacunas.md`: itens novos vindos da análise do plugin.

## 2026-12-11 (referências em vídeo)
- Novo: `scripts/analise/quadros.py` (curva de energia, folha de contato e recorte) com
  teste.
- Novo: `scripts/roblox/Superficie.luau` (cratera de placas que copiam o chão,
  rachaduras que se propagam e detritos; pool com teto) e `CameraShake.luau`.
- Novas referências:
  - `superficie.md`, `roblox-recursos.md`, `avaliacao.md` (rubrica) e `lacunas.md`;
  - `analises/` (Wind Moveset e VFX PRo);
  - `estudos/relampago.md`.
- `SKILL.md`: fluxo "Analisar uma referência". `fundamentos.md`: técnicas de estúdio.
  `receitas.md`: pisão com cratera e efeito longo em fases.

## 2026-12-11 (Blender)
- Novo: `scripts/blender/malhas_vfx.py` (anel, corte, cone e cúpula com UV para textura;
  FBX e JSON; flipbook de malha no formato do Niagara Baker).
- Novo: `scripts/roblox/malha_editavel.luau` (testa a malha no Studio sem upload).
- Nova referência `blender.md`: qual ferramenta para cada asset, resultados no Roblox e
  avaliação dos repositórios uiverse e Sculta (não adotados).

## 2026-12-10 (qualidade das texturas)
- Texturas refeitas após inspeção visual e teste em partícula: detalhe, clarao, anel e
  brasa; `montar_alfa.py` recentra o warp e não aplica mais ganho na brasa.
- O shader virou arquivo único (`vfx_pipeline/gerador.hlsl`).
- Novo: `scripts/pos/inspecionar.py` (folha de contato e métricas).
- Referências: como aprovar texturas, testar no Roblox sem upload e projetar para
  erosão, Detail e Warp.

## 2026-12-10 (toolset da Unreal)
- Novo: `scripts/unreal/vfx_pipeline/` (toolset `VFXPipelineTools`: gerar texturas,
  exportar textura, servir PNGs) com testes e `init_unreal.py`. Testado na 5.8.

## 2026-12-10 (revisão com skills e MCPs)
- Novos: `scripts/roblox/VFX.luau` (pool testado em Play) e `VFXCliente.client.luau`.
- `roblox.md`: onde o script de cliente roda, detecção de celular por `PreferredInput`,
  validação no servidor, unidade de `Stats` e alerta sobre GPU medindo espera.
- `unreal.md`: ferramentas do MCP úteis, limites do `ProgrammaticToolset`, receita de
  toolset Python, mapa Niagara → Roblox, aviso antes de `gerar_texturas.py`.
- `problemas.md`: `RefreshTools`, porta ocupada, PIE, proxy e GPU.
- `medir_desempenho.luau` dispara em `Heartbeat`; `exportar_atlas.py` falha com exceção.

## 2026-12-10 (revisão)
- Corrigido: `servir_texturas.py` não achava os arquivos gerados; agora serve
  `Saved/VFXExport/final/VFX_*.png`.
- `montar_alfa.py` avisa sobre warp com gamma e recusa saída igual à entrada.
- `medir_desempenho.luau` falha se não puder ler as Stats, em vez de reportar 0 ms.
- Novos: `requirements.txt`, `test_pos.py`, referências `fundamentos.md`, `receitas.md` e
  `problemas.md`.
- Atualizadas as referências de Unreal (MCP, pastas, licença), Roblox (upload, pool,
  UnreliableRemoteEvent), partículas e arte/desempenho.
- Luau e scripts da Unreal alterados ou novos ainda não foram executados.

## 2026-12-10
- Primeira versão: pipeline Unreal para Roblox, referências sobre Detail/Warp/Alpha
  Erosion, scripts de textura, flipbook, comparação e medição.
- Os scripts configuráveis ainda não foram executados após serem generalizados.
