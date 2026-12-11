# Biblioteca de texturas do plugin VFX Studio

Plugin pago de Roblox Studio, comprado pelo usuário, que afirma ter licença para uso em
jogos publicados, respeitados os termos do plugin. Não li esses termos.

**Este repositório é público.** Não entram aqui IDs, imagens, scripts nem a lista de
texturas do plugin. Só o método. Os IDs ficam no projeto do jogo (`projetos/`, fora do Git).

## O que consegui e o que não [testado]
- Ver o painel: `list_plugin_guis` + `capture_plugin_gui` (id `edit_cloud_<n>_VFXStudioDocked`).
- Ler a interface: `execute_luau` no datamodel Edit, em `PluginGuiService` (a janela de
  título "VFX Studio"). A grade é virtual: poucos itens `VFXItem_N` reciclados; o
  `Image` dos itens não mostra a textura real (todos leem o mesmo ID de espaço reservado).
- Clicar: `user_mouse_input` com `plugin_gui_id`, nas coordenadas `AbsolutePosition +
  AbsoluteSize/2` do item.
- **Ler o ID real:** clicar no item abre `Main.DisplayInfo` com `NameFrame`, `IDFrame` e
  `KeywordsFrame` (TextBox). O `Keywords` traz a categoria e o layout (ex. "4x4" = flipbook
  de grade 4x4). Leia `IDFrame.TextBox.Text`.
- O ID carrega no place (`ContentProvider:PreloadAsync` deu Success) e renderizou em um
  ParticleEmitter em Play. A grade 4x4 apareceu inteira em um quadrado: sem
  `FlipbookLayout = Grid4x4` o sheet aparece todo.
- `AssetService:CreateEditableImageAsync` é **negado** ("no permission to load asset"): não
  dá para baixar os pixels, nem processar no pós. Só usar o ID como está.
- O plugin lista milhares de itens (canvas de ~1,3 milhão de px, 1 coluna); abas
  All/User/Static/Flipbook; categorias (Impact, Smoke, Text, Slashes, Water, Beam, Fire,
  Flare, Energy, Lightning, Circle, Swirl, Ground, Spec, Form, Star, Other).
- Clicar no card de **scripts** pode inserir um item **diferente** do clicado (a lista
  muda após o primeiro clique). Sempre ler o nome do que entrou e apagar o que não serve.

## Como entra no fluxo
1. Escolher no plugin (busca ou categoria) e ler o ID + Keywords pelo `DisplayInfo`.
2. Usar o ID como `Texture` do emitter; se o Keywords diz "NxN", ajustar `FlipbookLayout`
   e `FlipbookFramerate` (1..30).
3. Guardar o ID escolhido no projeto do jogo, com a categoria e o uso. Nada no repositório.
4. Comparar no Play com a textura própria (`comparar_quadros.luau`) e medir
   (`medir_desempenho.luau`). Biblioteca pronta serve para o primeiro esboço; textura
   própria só se a leitura do efeito pedir.
5. Se o jogo precisar de textura que a biblioteca não tem, gerar com `scripts/pos/`.

## Não testado
Mobile; fluxo de busca por palavra-chave; leitura em lote dos IDs (exigiria clicar item
por item); condições exatas da licença.
