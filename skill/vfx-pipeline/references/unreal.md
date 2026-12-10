# Unreal 5.8: criação e exportação

Caminhos do projeto: veja `projetos/`. Sugestão: scripts em `PROJETO/Scripts`, saída em
`Saved/VFXExport`. Se faltarem toolsets no MCP, ligue o plugin AllToolsets no .uproject
(faça backup antes).

## Conectar
- No console do editor: `ModelContextProtocol.StartServer`.
- Fechar a Unreal derruba o MCP ("fetch failed"); peça para reabrir e iniciar de novo.
- Se existir, carregue a skill `unreal-engine-skills-for-claude-code:unreal-mcp`.

## Rodar Python pelo MCP
Não há ferramenta direta; o caminho que funcionou é digitar no console do editor:
1. `SlateInspectorToolset.Observe` com "" para obter as referências.
2. `Click` no campo do console (foi `tb1` na janela principal; a ref muda).
3. `Type` com `py "C:/.../script.py"` e `submit: false`.
4. `PressKey` Enter. (`submit: true` já falhou.)
5. Confirme pelo log `Saved/Logs/PROJETO.log`: faça o script emitir `unreal.log("VFX_... fim")`.

## Flipbook Baker
- Atlas 2048 com quadros de 512 (4x4).
- Exportar quadros avulsos não gerou PNG. Exporte o atlas com
  `scripts/unreal/exportar_atlas.py` (sai em EXR).
- Alterar as configurações do baker por set_properties não afetou o editor aberto;
  os valores foram digitados na interface.
- Janela do Niagara fechada: reabra com OpenEditorForAsset.

## Texturas procedurais (`scripts/unreal/gerar_texturas.py`)
Material unlit com nó Custom (HLSL: ruído tileável, fbm, celular) e parâmetro `Mode`,
desenhado em render target RGBA8 e exportado em PNG.

| Mode | Nome | Tamanho | Uso |
|---|---|---|---|
| 0 | detalhe | 256 | veios incandescentes, tileável |
| 1 | warp | 128 | vetores em R e G |
| 2 | clarao | 512 | estouro irregular |
| 3 | anel | 256 | onda de choque quebrada |
| 4 | brasa | 256 | nuvem granulada para dissolver |

O alfa sai zerado: monte-o com `scripts/pos/montar_alfa.py`.
O script apaga as expressões do material e recria a cada execução.

## Pós-processamento (no ambiente Linux)
- `scripts/pos/flipbook_do_atlas.py atlas.exr saida.png`: corta o centro de cada quadro,
  descarta o quadro 0, soma glow, tonemap `1-exp(-x*0.24)`, alfa = maior canal, borda
  suave para um quadro não sangrar no outro. Requer OpenEXR, scipy, Pillow, numpy.
- `scripts/pos/montar_alfa.py pasta_entrada pasta_saida`.

## Licença
O EULA da Unreal tem restrições sobre usar conteúdo para treinar modelos de IA;
relevante se os assets forem reaproveitados para isso.
