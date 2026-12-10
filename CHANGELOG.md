# Changelog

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
