# Rubrica de aprovação de um efeito

Um efeito só fecha com **captura no Play comparada lado a lado** com a referência ou com
a versão anterior, nos mesmos tempos relativos (antecipação, impacto, pico, dissipação).

Dê nota de 0 a 3 em cada critério, com a evidência: quadro, captura ou número.
- 0 = falta;
- 1 = fraco;
- 2 = bom;
- 3 = no nível da referência.

Aprova com tudo ≥ 2 e desempenho = 3.

| Critério | Pergunta | Evidência típica |
|---|---|---|
| Leitura | Em 0,1 s dá para entender o que aconteceu? | um quadro congelado no impacto |
| Silhueta | A forma lê em cinza, sem cor? | captura dessaturada |
| Timing | Há antecipação, impacto curto, hold e dissipação? Os tempos batem com a intenção? | tabela de quadros (`quadros.py energia`) |
| Contraste | Há um momento de valor extremo (quadro vazio, escuro ou clarão)? | quadros do impacto |
| Cor | Núcleo quente ou claro e borda fria ou saturada? Cabe na paleta do jogo? | recorte ampliado |
| Camadas | Grande, médio e pequeno, com ritmos diferentes? | lista de camadas |
| Profundidade | Tem algo perto, no meio e no fundo? Projeta luz ou sombra? | captura em ângulo baixo |
| Integração | Conversa com o chão e o ambiente (cratera, poeira, luz no chão)? | captura de cima |
| Fluidez | Sem estalo, sem pop de partícula e sem flipbook travado? | sequência a 20 fps |
| Escala | O tamanho bate com o personagem e com o golpe? | captura com personagem |
| Desempenho | Instâncias, partículas vivas e ms medidos dentro do orçamento (`arte-e-desempenho.md`)? | `medir_desempenho.luau` |

Registre a nota em `aprendizados.md`. O que ficou abaixo de 2 vai para `lacunas.md` com
o motivo.
