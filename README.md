# vfx-pipeline

Conhecimento e ferramentas de VFX para jogos, da Unreal/Niagara ao Roblox via MCP.

A pasta `skill/vfx-pipeline/` traz a skill: instruções (`SKILL.md`), referências e scripts.

## Conteúdo
| Referência | Assunto |
|---|---|
| [fundamentos](skill/vfx-pipeline/references/fundamentos.md) | blending, overdraw, textura, flipbook, ruído |
| [receitas](skill/vfx-pipeline/references/receitas.md) | impacto, explosão, aura, fumaça, rastro |
| [arte e desempenho](skill/vfx-pipeline/references/arte-e-desempenho.md) | leitura, orçamento, medição |
| [recursos de partículas](skill/vfx-pipeline/references/recursos-particulas.md) | Detail, Warp, Alpha Erosion |
| [Unreal](skill/vfx-pipeline/references/unreal.md) | MCP, Baker, texturas, pós-processamento |
| [Roblox](skill/vfx-pipeline/references/roblox.md) | upload, estrutura, teste |
| [Blender](skill/vfx-pipeline/references/blender.md) | malhas de efeito, flipbook de malha |
| [recursos do Roblox](skill/vfx-pipeline/references/roblox-recursos.md) | propriedades e limites, com situação de cada fato |
| [superfície](skill/vfx-pipeline/references/superficie.md) | cratera, rachaduras, detritos |
| [avaliação](skill/vfx-pipeline/references/avaliacao.md) e [lacunas](skill/vfx-pipeline/references/lacunas.md) | rubrica de aprovação e o que falta |
| [análises](skill/vfx-pipeline/references/analises/) e [estudos](skill/vfx-pipeline/references/estudos/) | vídeos de referência e efeitos dissecados |
| [problemas](skill/vfx-pipeline/references/problemas.md) | sintoma, causa, correção |
| [aprendizados](skill/vfx-pipeline/references/aprendizados.md) | o que foi testado |

## Requisitos
- Roblox Studio com MCP.
- Unreal Engine 5.8 com os plugins Unreal MCP e All Toolsets.
- Opcional: Blender 4.2+ com o add-on MCP, para malhas de efeito.
- ffmpeg no PATH, para analisar vídeos de referência (`scripts/analise/quadros.py`).
- Python 3 para o pós-processamento. Na pasta `skill/vfx-pipeline/scripts/pos`:

```powershell
python -m pip install -r requirements.txt
```
```powershell
python test_pos.py
```

## Instalar a skill
Compacte a pasta `vfx-pipeline` em um zip, renomeie para `vfx-pipeline.skill` e envie
onde você gerencia suas skills.

## Atualizar
1. Registre em `skill/vfx-pipeline/references/aprendizados.md`.
2. Corrija a referência afetada e anote em `CHANGELOG.md`.
3. Commit.

Este repositório é público. Dados de jogos (pasta `projetos/`), senhas, chaves de API
e cookies não entram aqui.
