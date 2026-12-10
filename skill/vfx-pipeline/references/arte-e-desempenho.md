# Direção de arte e orçamento

## Leitura
- Ordene as camadas no tempo: clarão, onda de choque, elemento principal, resíduo.
- Defina o elemento de assinatura e não deixe nada cobri-lo (use ZOffset: positivo
  aproxima da câmera, sem mudar o tamanho na tela).
- Erro já cometido: brasas brilhantes demais viraram uma massa branca que escondeu as
  faíscas. Correção: menos partículas, Brightness e LightEmission menores, mais velocidade.
- A paleta é de cada jogo: veja `projetos/`.

## Princípios (`suposição`: prática comum de VFX, ajuste por teste)
- **Silhueta primeiro.** O efeito deve ser reconhecível em preto e branco.
- **Valor antes de cor.** Um ponto quase branco no centro, cor saturada ao redor, borda
  escura ou transparente.
- **Ataque rápido, saída lenta.** Pico nos primeiros quadros; o resto é dissipação.
- **Variar.** Faixas em `Lifetime`, `Speed`, `Rotation` e tamanho, para repetições não
  parecerem carimbo.
- **Hierarquia no jogo.** Efeito frequente é discreto; o raro pode ser grande. Perigo para
  o jogador não pode se confundir com efeito dele.

| Camada | Janela | Função |
|---|---|---|
| clarão | 0 a 0,08 s | marca o instante |
| onda de choque | 0 a 0,25 s | mostra área e força |
| elemento principal | 0,05 a 0,5 s | identidade |
| resíduo | 0,2 a 1 s | peso e continuidade |

## Conforto visual
Evite piscar a tela mais de três vezes por segundo, sobretudo em vermelho e em área grande
([WCAG 2.3.1](https://www.w3.org/WAI/WCAG21/Understanding/three-flashes-or-below-threshold.html)).

## Orçamento de referência por impacto
- Cerca de 16 partículas no PC e 9 no celular, 5 emissores, 1 luz só no PC.
- Texturas: warp 128, demais 256, clarão 512, flipbook 1024.

Limites da engine ([guia de ParticleEmitter](https://create.roblox.com/docs/effects/particle-emitters),
`lido em fonte`): um emissor cria até 400 partículas por segundo (100 no celular), vida
máxima de 20 s, e aparelhos com pouca memória **desligam flipbooks**. O efeito precisa ser
legível parado no primeiro quadro.

## Onde está o custo
1. **Overdraw:** camadas transparentes grandes sobrepostas. É o primeiro suspeito.
2. **Memória de textura:** 1024x1024 ocupa 4x a de 512x512, não importa o tamanho do
   arquivo ([guia de desempenho](https://create.roblox.com/docs/performance-optimization/improve)).
3. **Partículas e emissores vivos** ao mesmo tempo: pool com teto.
4. **Luzes dinâmicas:** poucas, curtas, só no PC.

Para reduzir: partícula menor antes de menos partícula; vida mais curta; uma textura boa em
vez de três camadas parecidas; não emitir fora da tela ou longe da câmera.

## Medir com método
Uma variável por vez, cenário vazio como base, duas rodadas, mesmo ângulo e qualidade
gráfica. Diferença menor que a variação entre rodadas não é resultado.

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
