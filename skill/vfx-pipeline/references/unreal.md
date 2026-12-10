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
- Com a busca de ferramentas ligada (padrão), só aparecem `list_toolsets`, `describe_toolset`
  e `call_tool`. Descubra com os dois primeiros e chame com `call_tool`.
- Serialize chamadas que mexem no mesmo asset; confira o resultado de cada uma.
- Fechar a Unreal derruba o MCP ("fetch failed"); peça para reabrir e iniciar de novo.
- Se existir, carregue a skill `unreal-engine-skills-for-claude-code:unreal-mcp` e veja
  `AgentSkillToolset.ListSkills`: skills do projeto têm prioridade.

Ferramentas úteis para este pipeline (`testado`: existem na 5.8 com All Toolsets):

| Toolset | Ferramenta | Uso |
|---|---|---|
| `EditorToolset.LogsToolset` | `GetLogEntries` (categoria `LogPython`, padrão `VFX_`) | confirmar que um script rodou |
| `EditorToolset.EditorAppToolset` | `IsPIERunning`, `StopPIE` | não gerar assets com PIE ativo |
| `EditorToolset.EditorAppToolset` | `OpenEditorForAsset`, `CaptureAssetImage` | reabrir o Niagara; ver a textura gerada |
| `editor_toolset...TextureTools` | `import_file`, `get_size` | trazer um PNG de volta e conferir tamanho |
| `NiagaraToolsets.NiagaraToolset_System` | inspeção e edição de sistemas | conferir o efeito antes do Baker |

`ProgrammaticToolset.execute_tool_script` **não** roda os scripts do pipeline: o sandbox só
importa `re, copy, datetime, math, json, time`, sem `unreal` (`testado`).

## Toolset do pipeline (caminho preferido)
`scripts/unreal/vfx_pipeline/` + `scripts/unreal/init_unreal.py` viram ferramentas do MCP
(`testado` na 5.8: 6 testes passaram e o servidor respondeu 200/404 por HTTP).
1. Copie os dois para `PROJETO/Content/Python/` (peça autorização: mexe no projeto).
2. Reinicie o editor; o `init_unreal.py` registra o toolset ao abrir.
3. `describe_toolset` em `vfx_pipeline.toolset.VFXPipelineTools`:
   - `generate_textures`: os cinco PNGs em `Saved/VFXExport/texturas` (recusa com PIE);
   - `export_texture`: textura → `Saved/VFXExport/<file_name>` (PNG, EXR, TGA ou HDR);
   - `serve_files` / `stop_serving`: `final/<prefixo>*.png` em `http://127.0.0.1:8765`.
4. Testes: `AutomationTestToolset.DiscoverTests`, depois
   `RunTestsByFilter` com `StartsWith:AI.Toolsets.VFXPipeline`.

Depois de editar os `.py`, reinicie o editor (ou use `reload_remote.py` com Remote Execution
ligado) e rode `DiscoverTests` com `bForceRediscover`.

## Rodar Python pelo console (sem o toolset)
Nenhuma ferramenta padrão executa Python arbitrário. Sem o toolset, digite no console do
editor (`testado`; falha com a janela da Unreal minimizada, porque o Slate não a enxerga):
1. `SlateInspectorToolset.Observe` com "" para obter as referências.
2. `Click` no campo do console (foi `tb1` na janela principal; a ref muda).
3. `Type` com `py "C:/.../script.py"` e `submit: false`.
4. `PressKey` Enter. (`submit: true` já falhou.)
5. Confirme com `LogsToolset.GetLogEntries` (`LogPython`, `VFX_`): faça o script emitir
   `unreal.log("VFX_... fim")`.

## Do Niagara para o Roblox
O efeito não roda na Unreal em jogo: o Niagara só serve para criar e assar. O que muda:

| Na Unreal | No Roblox |
|---|---|
| User parameter (`User.SpawnRate`) | atributo no emissor (`EmitCount`) |
| pool (`ENCPoolMethod::AutoRelease`) | pool do módulo `VFX.luau` |
| emissor GPU com bounds fixos | não existe; partícula é sempre da engine |
| módulos em ordem por estágio | curvas `Size`, `Transparency`, `Color` por emissor |

Antes de assar, confira o efeito: `stat Niagara` e `fx.Niagara.Debug.Hud Enabled=1` no
console (skill `gamedev:unreal-niagara`, `lido em fonte`). Bounds pequenos cortam o efeito
na captura.

## Flipbook Baker
- Atlas 2048 com quadros de 512 (4x4).
- Exportar quadros avulsos não gerou PNG. Exporte o atlas com
  `scripts/unreal/exportar_atlas.py` (sai em EXR).
- Alterar as configurações do baker por set_properties não afetou o editor aberto;
  os valores foram digitados na interface.
- Janela do Niagara fechada: reabra com OpenEditorForAsset.
- Enquadre o efeito no centro: `flipbook_do_atlas.py` usa só a metade central de cada
  quadro (pixels 128 a 383 dos 512).

## Texturas procedurais (`scripts/unreal/vfx_pipeline/gerador.hlsl`)
Material unlit com nó Custom (HLSL: ruído tileável, fbm) e parâmetro `Mode`, desenhado em
render target RGBA8 e exportado em PNG. O shader fica só no `gerador.hlsl`, lido a cada
chamada por `gerar_texturas.py` e pelo toolset: copie a pasta `vfx_pipeline/` junto. Editar
o `.hlsl` não exige reiniciar o editor.

| Mode | Nome | Tamanho | Uso |
|---|---|---|---|
| 0 | detalhe | 256 | veios incandescentes, tileável |
| 1 | warp | 128 | vetores em R e G |
| 2 | clarao | 512 | estouro irregular |
| 3 | anel | 256 | onda de choque quebrada |
| 4 | brasa | 256 | nuvem granulada para dissolver |

O alfa sai zerado: monte-o com `scripts/pos/montar_alfa.py`.
O script apaga as expressões do material e recria a cada execução: peça para o usuário
salvar o projeto antes e depois, e não rode com PIE ativo (`IsPIERunning`).

O warp guarda dados, não cor: 0,5 precisa sair como 128. Se sair perto de 188, o export
aplicou gamma sRGB; `montar_alfa.py` avisa quando isso acontece.

## Aprovar as texturas no olho (`testado`)
Tamanho e alfa certos não bastam. Antes do upload:
1. `python scripts/pos/inspecionar.py texturas final folha.png` e **abra a imagem**.
2. Procure: miolo branco chapado, simetria torta, canvas desperdiçado (`raio_max` baixo),
   emenda nas tileáveis (`emenda_x/y` bem acima de 1,5) e alfa na borda.
3. Teste em partícula (abaixo e em `roblox.md`), com erosão em várias idades.

Defeitos que só a imagem mostrou, e a correção:

| Textura | Defeito | Correção |
|---|---|---|
| detalhe | quase toda branca e amarela; no Detail lavava a partícula | base escura, veios finos |
| warp | média 135, empurrava para um lado | `montar_alfa.py` recentra em 127,5 |
| clarao | torto, pontas até 69% do raio, núcleo em disco duro | 12 raios repartidos, núcleo suave |
| anel | "quebrado" saía quase inteiro | máscara de falhas por ângulo |
| brasa | miolo estourado; erosão 0,8 ainda deixava um bloco sólido | sem ganho de 1,5, alfa em degradê |

Iterar fora do editor funciona: uma porta numpy do HLSL ficou a menos de 1 nível (de 255)
em média do PNG da Unreal. Confirme sempre na engine.

### No Niagara
`testado` com material translúcido unlit (`textura × ParticleColor`), emissor
`SimpleSpriteBurst`, `Lifetime` alto, `StartPIE` em Simulate e `CaptureViewport`:
- no editor sem Simulate o burst não aparece na captura;
- a exposição automática deixa cor 1 preta contra o céu: `Color` do emissor precisa de
  valores na casa dos milhares;
- `CaptureViewport` funciona com a janela minimizada e exige `captureTransform` e
  `annotations` preenchidos.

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
