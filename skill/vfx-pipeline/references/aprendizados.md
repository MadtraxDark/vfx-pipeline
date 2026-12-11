# Aprendizados (mais novos no topo)

Situação: `testado`, `lido em fonte` ou `suposição`.

## 2026-12-11 (ideias do Qwinkle's Particles 2)
- lido em fonte: o plugin pago (qwinkleparticles2.com) usa partículas feitas de Part ou
  malha, movidas por módulo no cliente:
  - pool com teto de 1000;
  - curvas com até 20 pontos;
  - escalar tamanho e tempo juntos;
  - flipbook em malha trocando Decals;
  - efeitos de tela como emissores.
  Isso confirma o caminho da skill: cliente, pool e teto.
- feito: `Ajustes.luau` (sequencia, animar, tela, escalar), `FlipbookMalha.luau`,
  `pos/cortar_atlas.py` (testado em `test_pos.py`).
- testado em Play: `Ajustes` 28 e `FlipbookMalha` 12 verificações, mais captura do flipbook em Part. Nenhum bug novo.

## 2026-12-11 (referências em vídeo e rachaduras no chão)
- testado: `quadros.py` com vídeo sintético (pico do clarão em 1,000 s) e nos dois vídeos
  do usuário (`analises/`).
- testado: a rachadura do vídeo Wind é geometria. Há sombra, silhueta fora do plano e o
  grid do chão continua nas placas. Ela surge sob um clarão de 2 a 3 quadros.
- testado: `Superficie.luau` em Play, no Client, com chão próprio:
  - 120 peças em 5,7 ms;
  - limpeza total;
  - pool robusto a peças destruídas por fora (detecção por `Destroying`; `pcall` em
    `Parent = nil` não detecta);
  - Texture copiada com offset alinhado;
  - Terrain lê a cor por `GetMaterialColor`;
  - a grama cobre frestas.
- testado: 22° e espessura 1,2 parecem anel de pedras; 11° e 0,7 com irregularidade
  parecem chão quebrado. O disco escuro deve parar na borda interna do anel de fora.
- lido em fonte: módulos de cratera do DevForum (raycast, cópia de Material e Color, anel
  e Tween) não copiam Texture nem MaterialVariant. Nenhum usa EditableMesh. Fatos de API
  das páginas oficiais estão em `roblox-recursos.md`.
- lido em fonte (código no place): estudo do relâmpago em `estudos/relampago.md`. A
  conversa original não estava acessível.
- testado: `CameraShake.luau` em Play:
  - pico 0,89 em 150 ms;
  - FOV 70 → 72,1 → 70 no fim;
  - desliga sozinho;
  - a 500 studs não treme.
- não testado:
  - chão inclinado;
  - celular;
  - medição de GPU da cratera.

## 2026-12-11 (Blender no pipeline)
- testado: `malhas_vfx.py` no Blender 5.3.1 pelo MCP: quatro malhas passam nos asserts,
  a textura segue a UV sem emenda e o FBX reimportado mantém tamanho e eixo.
- testado: `flipbook_anel` gera um atlas que o `flipbook_do_atlas.py` aceita sem mudança;
  mundo novo do Blender vem cinza e virava alfa (corrigido).
- testado: EditableMesh + `CreateMeshPartAsync` monta a malha sem upload (no Edit; em Play só
  com "Allow Mesh / Image APIs" ligado, desligado em 2026-12-11: ver `niagara-tecnicas.md`);
  conversão de eixo e de V conferida; o verso não aparece; textura em MeshPart não brilha
  nem recorta alfa; ForceField brilha. Detalhes em `blender.md`.
- lido em fonte: uiverse e Sculta não trazem nada específico de VFX (motivos em `blender.md`).
- não testado: Import 3D (upload), animação da onda de choque, SurfaceAppearance com
  asset enviado, Unreal importando os FBX.

## 2026-12-10 (validação visual das cinco texturas)
- testado: as texturas passavam em tamanho e alfa, mas tinham defeitos visíveis em quatro
  das cinco, mais viés no warp. Tabela em `unreal.md`.
- testado: texturas corrigidas em partícula no Niagara (clarao, anel, brasa) e no
  ParticleEmitter (as cinco, com Detail, Warp e AlphaErosion), antes e depois lado a lado.
- testado: `rbxasset://` de uma subpasta do `content` do Studio carrega em `Texture`,
  `DetailContent` e `WarpContent`, sem upload.
- testado: o HLSL novo compila na UE 5.8.
- testado: depois de reiniciar o editor, `generate_textures` com o HLSL novo deu PNGs a
  menos de 1 nível (de 255) em média da porta numpy usada nos testes de partícula (no
  detalhe, 0,82% dos pixels diferem mais de 10); 6/6 testes do toolset passaram.
- não testado: rolagem e rotação animadas, celular, jogo publicado.

## 2026-12-10 (revisão com skills de Roblox e Unreal, testes pelos MCPs)
- testado: `VFX.luau` em Play com modelos de teste: teto, reuso, corte por distância,
  versão desconhecida cai em V1, escala 2.
- testado: `comparar_quadros.luau` (30 emissores congelados) e `medir_desempenho.luau`
  (versão com Heartbeat) rodam sem erro no Client.
- testado: `Stats.Render*FrameTime` em segundos; nesta sessão a GPU deu ~17 ms até no
  cenário vazio, ou seja, espera e não custo.
- testado: `UserInputService.PreferredInput` e `ParticleFlipbookLayout.Custom` existem no
  Studio 0.750; padrões do beta conferem.
- testado: Vector3 com NaN passa em `Magnitude > 100`; `v ~= v` detecta.
- testado: `ProgrammaticToolset` da Unreal não importa `unreal`; `LogsToolset.GetLogEntries` funciona.
- testado: toolset `VFXPipelineTools` na Unreal 5.8: registrado pelo `init_unreal.py` ao
  reiniciar, 6/6 testes do `AutomationTestToolset`, `serve_files` devolveu 200 (PNG) e 404.
- testado: com a janela da Unreal minimizada, o `SlateInspectorToolset` não vê nenhuma
  janela e `CaptureEditorImage` falha; o console por Slate não serve nesse caso.
- testado: o shell não grava nem apaga em `Documents` (proteção de pastas); a Unreal grava.
- não executado: `VFXCliente.client.luau`, o exemplo de validação no servidor e as mudanças
  em `exportar_atlas.py`.

## 2026-12-10
- testado: `montar_alfa.py` e `flipbook_do_atlas.py` com entradas sintéticas (`test_pos.py`).
- testado (lendo o código): o servidor de texturas procurava `*_final.png`, nome que nenhum
  script gerava; corrigido para `final/VFX_*.png`.
- lido em fonte: Detail compõe depois da erosão; pixels erodidos não são descartados.
- lido em fonte: UnreliableRemoteEvent descarta pacotes acima de 1000 bytes.
- atenção: o repositório no GitHub é público; `projetos/` e imagens de jogos ficam só locais.
- testado: os 19 recursos renderizam no Studio com o beta ligado.
- testado: em qualidade gráfica 1 a distorção não apareceu (um teste).
- testado: no Edit alguns flipbooks travam no quadro 0; no Play animam.
- testado: alterações no datamodel Client não persistem.
- testado: V2 sem os recursos beta continua legível (simulado desligando as propriedades).
- testado: upload por localhost funciona e cai na conta pessoal.
- testado: Open Cloud para upload retornou 403.
- lido em fonte: jogo publicado ignora os recursos durante o beta.
- suposição: imagens da conta pessoal carregam em jogo de grupo; conferir publicado.
