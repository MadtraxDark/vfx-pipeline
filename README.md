# vfx-pipeline

Skill de VFX para jogos: cria o efeito na Unreal/Niagara ou no Blender, reconstrói no
Roblox via MCP e prova que ficou bom (captura, comparação de quadros e medição).

A skill vive em [`skill/vfx-pipeline/`](skill/vfx-pipeline/): instruções (`SKILL.md`),
referências e scripts. Responde em português do Brasil.

## O que ela faz
- **Efeitos prontos:** impacto de faísca, cratera com rachaduras e detritos, onda de choque
  em malha, camera shake. Receitas com valores exatos em `receitas.md`.
- **Texturas e malhas:** gera texturas procedurais, monta flipbook a partir da Unreal ou do
  Blender, faz pós-processamento (alfa, tonemap, borda) e recorta spritesheets.
- **Teste no Roblox:** monta o efeito no Studio, compara antes e depois em quadros
  congelados e mede custo (partículas vivas, instâncias, ms).
- **Referências em vídeo:** extrai curva de energia e folha de contato para dissecar um
  efeito de terceiros.
- **Memória:** cada fato guarda sua situação (`testado`, `lido em fonte` ou `suposição`).

## Referências
| Referência | Assunto |
|---|---|
| [fundamentos](skill/vfx-pipeline/references/fundamentos.md) | blending, overdraw, textura, flipbook, ruído, técnicas de estúdio |
| [receitas](skill/vfx-pipeline/references/receitas.md) | impacto, explosão, aura, fumaça, rastro |
| [arte e desempenho](skill/vfx-pipeline/references/arte-e-desempenho.md) | leitura, orçamento, medição |
| [recursos de partículas](skill/vfx-pipeline/references/recursos-particulas.md) | Detail, Warp, Alpha Erosion |
| [recursos do Roblox](skill/vfx-pipeline/references/roblox-recursos.md) | propriedades e limites, com situação de cada fato |
| [Niagara como referência](skill/vfx-pipeline/references/niagara-tecnicas.md) | técnicas de Niagara adaptadas ao Roblox e plano de melhorias |
| [Unreal](skill/vfx-pipeline/references/unreal.md) | MCP, Baker, texturas, pós-processamento |
| [Blender](skill/vfx-pipeline/references/blender.md) | malhas de efeito, Cell Fracture, rig e animação Studio ↔ Blender |
| [Roblox](skill/vfx-pipeline/references/roblox.md) | upload, estrutura, teste |
| [superfície](skill/vfx-pipeline/references/superficie.md) | cratera, rachaduras, detritos |
| [biblioteca do VFX Studio](skill/vfx-pipeline/references/biblioteca-vfxstudio.md) | como ler e usar as texturas do plugin (sem IDs) |
| [avaliação](skill/vfx-pipeline/references/avaliacao.md) e [lacunas](skill/vfx-pipeline/references/lacunas.md) | rubrica de aprovação e o que falta |
| [análises](skill/vfx-pipeline/references/analises/) e [estudos](skill/vfx-pipeline/references/estudos/) | vídeos de referência e efeitos dissecados |
| [problemas](skill/vfx-pipeline/references/problemas.md) | sintoma, causa, correção |
| [aprendizados](skill/vfx-pipeline/references/aprendizados.md) | o que foi testado, com data e evidência |

## Scripts
Em [`skill/vfx-pipeline/scripts/`](skill/vfx-pipeline/scripts/):

| Pasta | Roda em | Conteúdo |
|---|---|---|
| `roblox/` | Roblox Studio (Luau) | `VFX`, `Superficie`, `CameraShake`, `Ajustes`, `FlipbookMalha`, `malha_editavel`, `comparar_quadros`, `medir_desempenho` |
| `unreal/` | Unreal (Python) | geração de texturas, exportação de atlas, servidor local de texturas, toolset MCP |
| `blender/` | Blender (Python) | `malhas_vfx.py`: anel, corte, cone, cúpula, com UV, FBX e flipbook de malha |
| `pos/` | Python 3 | alfa, flipbook a partir do atlas, inspeção e recorte de spritesheet |
| `analise/` | Python 3 + ffmpeg | `quadros.py`: curva de energia, folha de contato e recorte de vídeo |

## Requisitos
- Roblox Studio com MCP.
- Unreal Engine 5.8 com os plugins Unreal MCP e All Toolsets (só para efeitos feitos na Unreal).
- Opcional: Blender 4.2+ com o add-on MCP, para malhas de efeito.
- ffmpeg no PATH, para analisar vídeos de referência.
- Python 3 para pós-processamento e análise.

Instale as dependências e rode os testes na pasta `skill/vfx-pipeline/scripts/pos`:

```powershell
python -m pip install -r requirements.txt
```
```powershell
python test_pos.py
```

Teste da análise de vídeo, em `skill/vfx-pipeline/scripts/analise`:

```powershell
python test_quadros.py
```

## Instalar a skill
Compacte a pasta `vfx-pipeline` em um zip, renomeie para `vfx-pipeline.skill` e envie
onde você gerencia suas skills.

## Limites conhecidos
- Sem celular real: custo em mobile é estimado, não medido.
- Upload no Roblox é permanente e fica fora dos testes; os testes usam conteúdo local.
- Malha procedural em Play (`EditableMesh`) exige "Allow Mesh / Image APIs" no jogo.
- Recursos beta (Detail, Warp, Alpha Erosion) são ignorados no jogo publicado: o efeito
  precisa ficar bom sem eles.

## Atualizar
1. Registre em `skill/vfx-pipeline/references/aprendizados.md`.
2. Corrija a referência afetada e anote em [`CHANGELOG.md`](CHANGELOG.md).
3. Commit.

Este repositório é público. Dados de jogos (pasta `projetos/`), senhas, chaves de API
e cookies não entram aqui.
