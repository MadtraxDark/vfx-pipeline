# Unreal 5.8: criação e exportação

Caminhos do projeto: veja `projetos/`. Sugestão: scripts em `PROJETO/Scripts`, saída em
`Saved/VFXExport`.

## Conectar
Fonte: [Unreal MCP na documentação da Epic](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor)
(`lido em fonte`, 2026-12-10).
- Plugins: **Unreal MCP** (`ModelContextProtocol`) e **All Toolsets**. Sem o segundo o
  servidor não expõe ferramentas. Ao editar o `.uproject`, faça backup antes.
- No console do editor: `ModelContextProtocol.StartServer` (porta padrão 8000, endereço
  `http://127.0.0.1:8000/mcp`). Também existem `StopServer`, `RefreshTools` e
  `ModelContextProtocol.GenerateClientConfig ClaudeCode`.
- O servidor não tem autenticação e só escuta no próprio computador. Não o exponha na rede.
- As ferramentas rodam uma por vez na thread do jogo: não dispare chamadas em paralelo.
- Fechar a Unreal derruba o MCP ("fetch failed"); peça para reabrir e iniciar de novo.
- Se existir, carregue a skill `unreal-engine-skills-for-claude-code:unreal-mcp`.

## Rodar Python pelo MCP
A documentação não descreve ferramenta que execute Python; o caminho que funcionou é digitar
no console do editor (`testado`):
1. `SlateInspectorToolset.Observe` com "" para obter as referências.
2. `Click` no campo do console (foi `tb1` na janela principal; a ref muda).
3. `Type` com `py "C:/.../script.py"` e `submit: false`.
4. `PressKey` Enter. (`submit: true` já falhou.)
5. Confirme pelo log `Saved/Logs/PROJETO.log`: faça o script emitir `unreal.log("VFX_... fim")`.

A melhorar: toolsets próprios podem ser escritos em Python (classe derivada de
`unreal.ToolsetDefinition`, registrada no `init_unreal.py`). Isso dispensaria digitar no
console (`suposição`, não testado).

## Flipbook Baker
- Atlas 2048 com quadros de 512 (4x4).
- Exportar quadros avulsos não gerou PNG. Exporte o atlas com
  `scripts/unreal/exportar_atlas.py` (sai em EXR).
- Alterar as configurações do baker por set_properties não afetou o editor aberto;
  os valores foram digitados na interface.
- Janela do Niagara fechada: reabra com OpenEditorForAsset.
- Enquadre o efeito no centro: `flipbook_do_atlas.py` usa só a metade central de cada
  quadro (pixels 128 a 383 dos 512).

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

O warp guarda dados, não cor: 0,5 precisa sair como 128. Se sair perto de 188, o export
aplicou gamma sRGB; `montar_alfa.py` avisa quando isso acontece.

## Pós-processamento (Python no PC)
Dependências em `scripts/pos/requirements.txt`; `scripts/pos/test_pos.py` confere o
ambiente. Pastas, dentro de `Saved/VFXExport`:

| Pasta | Conteúdo | Quem grava |
|---|---|---|
| `texturas/` | `vfx_*.png` crus | `gerar_texturas.py` |
| `final/` | `VFX_*.png` prontos | `montar_alfa.py` e `flipbook_do_atlas.py` |

```powershell
python scripts/pos/montar_alfa.py Saved/VFXExport/texturas Saved/VFXExport/final
```
```powershell
python scripts/pos/flipbook_do_atlas.py Saved/VFXExport/atlas.exr Saved/VFXExport/final/VFX_flipbook.png
```

`flipbook_do_atlas.py` corta o centro de cada quadro, descarta o quadro 0, soma glow,
aplica tonemap `1-exp(-x*0.24)`, usa o maior canal como alfa e suaviza a borda para um
quadro não sangrar no outro. O 16º quadro sai vazio.

`servir_texturas.py` serve só `final/VFX_*.png`.

## Licença
Conforme o [change log do EULA](https://www.unrealengine.com/eula-change-log/unreal), a
atualização 22 (2026-10-30) removeu a restrição de usar a tecnologia como entrada de IA
generativa, criada em 2024. Visto apenas em resultado de busca (a página recusou o acesso
automático): **confirme no texto do EULA antes de depender disso**. Conteúdo de terceiros
(Fab com "NoAI", por exemplo) segue os próprios termos.
