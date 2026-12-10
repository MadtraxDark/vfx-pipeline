# Direção de arte e orçamento

## Leitura
- Ordene as camadas no tempo: clarão, onda de choque, elemento principal, resíduo.
- Defina o elemento de assinatura e não deixe nada cobri-lo (use ZOffset).
- Erro já cometido: brasas brilhantes demais viraram uma massa branca que escondeu as
  faíscas. Correção: menos partículas, Brightness e LightEmission menores, mais velocidade.
- A paleta é de cada jogo: veja `projetos/`.

## Orçamento de referência por impacto
- Cerca de 16 partículas no PC e 9 no celular, 5 emissores, 1 luz só no PC.
- Texturas: warp 128, demais 256, clarão 512, flipbook 1024.

## Medição de 2026-12-10 (impacto de faísca, um PC, ~24 simultâneos, 60 FPS)

| Cenário | GPU (ms) | CPU de render (ms) |
|---|---|---|
| Vazio | 0,42 / 0,49 | 3,30 / 3,28 |
| V1 | 0,80 / 0,75 | 3,36 / 3,46 |
| V2 com beta | 0,85 / 0,77 | 3,64 / 3,64 |
| V2 sem beta | 0,73 / 0,84 | 3,47 / 3,58 |

A diferença entre V1 e V2 ficou na faixa da variação. Celular real: não medido.

## Qualidade gráfica 1 (um teste no Studio)
A distorção sumiu e a V2 ficou parecida com a versão sem beta.
