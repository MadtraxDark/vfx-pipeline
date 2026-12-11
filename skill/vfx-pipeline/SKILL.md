---
name: vfx-pipeline
description: Pipeline de VFX para jogos, da Unreal/Niagara e do Blender ao Roblox via MCP. Use sempre que o pedido envolver efeito visual, partículas, flipbook, textura de VFX, malha de efeito (onda de choque, corte, feixe, escudo), Detail/Warp/AlphaErosion ou desempenho de VFX.
---

# Pipeline de VFX

Fluxo para criar efeitos na Unreal, reconstruí-los no Roblox e provar que ficaram bons.
Responda em português do Brasil.

## Antes de começar

1. Leia `references/aprendizados.md`. Se o repositório `vfx-pipeline` estiver
   acessível (pasta no PC ou GitHub), leia a cópia de lá: ela é mais nova que a desta skill.
2. Confira os MCPs com uma chamada real (`list_roblox_studios`, `list_toolsets` e, se for
   usar o Blender, `get_objects_summary`).
   O status "failed" já apareceu com o MCP funcionando.
3. Veja o modo do Studio. Se o usuário estiver em Play, não interrompa sem avisar.
4. Reverifique o que muda com o tempo (estado do beta, propriedades, limites).
5. Identifique o projeto e leia `projetos/NOME/projeto.md`. Se for um projeto novo, crie
   essa ficha (caminhos, IDs, estrutura, paleta) e não herde valores de outro jogo.

## Mapa das referências

| Preciso de | Arquivo |
|---|---|
| Detail, Warp, Alpha Erosion | `references/recursos-particulas.md` |
| Criar na Unreal e exportar | `references/unreal.md` |
| Malha de efeito, flipbook de malha (e qual ferramenta usar) | `references/blender.md` |
| Enviar, montar e testar no Roblox | `references/roblox.md` |
| Direção de arte e orçamento | `references/arte-e-desempenho.md` |
| Teoria: blending, overdraw, flipbook, ruído | `references/fundamentos.md` |
| Montar impacto, explosão, aura, fumaça, rastro | `references/receitas.md` |
| Propriedades e limites de cada recurso do Roblox | `references/roblox-recursos.md` |
| Cratera, rachaduras e detritos no chão | `references/superficie.md` |
| Aprovar um efeito (rubrica) | `references/avaliacao.md` |
| O que a skill ainda não faz | `references/lacunas.md` |
| Vídeos de referência já analisados | `references/analises/` |
| Efeitos já feitos, dissecados | `references/estudos/` |
| Algo deu errado | `references/problemas.md` |
| Dados de um jogo específico | `projetos/` |
| Histórico do que foi testado | `references/aprendizados.md` |

## Fluxo

1. **Inspecionar** o efeito atual no Studio e capturar o "antes".
2. **Definir a leitura** do efeito: o que o jogador precisa entender em 0,1 s.
3. **Produzir** só o que as texturas atuais não dão: texturas e flipbooks de simulação na
   Unreal (Niagara + material procedural); malhas e flipbooks de malha no Blender.
4. **Pós-processar** (alfa, tonemap, borda), gerar a folha com `scripts/pos/inspecionar.py`,
   olhar a imagem e testar em partícula sem upload (`references/roblox.md`).
5. **Enviar** ao Roblox. Upload é permanente: confira o arquivo e diga para qual conta vai.
6. **Montar uma versão nova**, sem apagar a anterior (`Nome`, `Nome_V2`, ...).
7. **Comparar no Play** com quadros congelados (`scripts/roblox/comparar_quadros.luau`):
   antes, depois e depois sem recursos beta.
8. **Medir** (`scripts/roblox/medir_desempenho.luau`) e ajustar. Leia `get_console_output`
   e relate erros e avisos novos.
9. **Gravar a versão final no datamodel Edit** (mudanças feitas no Client somem ao parar).
10. **Registrar o aprendizado** (abaixo) e lembrar o usuário de salvar o place.

## Analisar uma referência (vídeo do usuário)

Faça isto a cada vídeo novo: é assim que a skill evolui.

1. **Medir:** rode `scripts/analise/quadros.py energia`. Os picos de mudança marcam os
   golpes.
2. **Olhar:** gere uma folha geral a 1,5 fps e folhas de cada golpe a 15 a 20 fps, com
   `--recorte` no detalhe. As saídas ficam fora do repositório.
3. **Desconstruir:** monte uma tabela com quadro, ms, camada, técnica provável e
   confiança. Separe geometria de textura: sombra, silhueta saindo do plano e luz mudando
   indicam geometria.
4. **Cruzar com a skill:** veja o que já existe (`receitas.md`, scripts) e o que falta.
   O que falta vai para `references/lacunas.md`.
5. **Pesquisar:** docs oficiais primeiro (`roblox-recursos.md`), depois a comunidade.
   Truque de fórum só vale depois de testado.
6. **Prototipar:**
   - use um isolamento: pasta própria no Client durante o Play ou um place de teste;
   - use uma câmera presa;
   - sem upload.
7. **Comparar:**
   - capture o protótipo nos mesmos tempos relativos da referência;
   - dê nota pela rubrica (`avaliacao.md`);
   - meça o desempenho.
8. **Registrar:**
   - análise em `references/analises/NOME.md` (só texto);
   - técnica na referência certa;
   - lacuna fechada ou aberta;
   - entrada em `aprendizados.md`.

## Regras de trabalho

- A criação artística acontece na Unreal/Niagara; o Roblox reconstrói de forma nativa.
- Use os MCPs de verdade; tutorial não substitui execução.
- O efeito precisa ficar bom **sem** recursos beta, porque o jogo publicado os ignora.
- Não adicione recurso só por ser novo: cada um precisa mudar algo visível.
- PC e celular: pouca partícula, pouca sobreposição grande, textura pequena.
- Preserve a versão original para comparação.
- Diga o que não foi testado (celular real, níveis gráficos, jogo publicado).

## Como manter esta skill viva

Ao fim de cada tarefa que ensinou algo:

1. Acrescente uma entrada em `references/aprendizados.md`: data, o que aconteceu,
   evidência e situação (`testado`, `lido em fonte` ou `suposição`).
2. Corrija a referência afetada. Informação velha deve ser substituída, não acumulada.
   O que vale só para um jogo vai em `projetos/`, não em `references/`.
3. Anote a mudança em `CHANGELOG.md` no repositório e faça o commit.
4. Ofereça o pacote `.skill` atualizado. A skill salva na conta só muda quando o
   usuário salva a nova versão.

Nunca grave senhas, chaves de API ou cookies no repositório.
Se o repositório for público, não envie a pasta `projetos/` (IDs, caminhos e código de jogos).
