# Análise: "VFX PRo" (vídeo vertical)

O vídeo foi enviado pelo usuário: 576x1024, 30 fps, 24,8 s. Os quadros não entram no
repositório.

É um único efeito longo: um portal ou buraco negro roxo numa arena. A legenda do próprio
vídeo diz que foi gerado em "um prompt" por uma IA. Logo, não é referência de autor
humano: vale pela composição, não pela técnica exata.

## Linha do tempo

| Tempo | Fase | O que aparece | Técnica provável |
|---|---|---|---|
| 0–1,3 s | Abertura | poça roxa no chão que cresce | malha de disco com textura girando ou Decal crescendo |
| 1,3–6 s | Fusão | o mundo inteiro tinge de roxo e a esfera surge | ColorCorrection forte (tom e contraste), esfera com textura de nebulosa em ForceField ou Neon |
| 6–11 s | Sustentação | esfera grande, reflexo no chão, névoa | o chão vira espelho: reflexo de cena ou cópia invertida da esfera |
| 11–17 s | Construção | pilares surgem e anéis dourados giram em volta (com marcas de relógio) | malhas de anel com textura, girando com Tween; pilares sobem do chão |
| 17,3–18,7 s | Colapso | a esfera fica preta (buraco negro) com anel brilhante e quebra em formato de 8 | troca de cor da esfera + anel aditivo; contraste máximo |
| 19,3–20 s | Explosão | estouro radial branco e roxo, raios finos | flipbook de explosão + partículas esticadas (VelocityParallel) |
| 20,7–22,7 s | Resíduo | nuvem roxa enorme, detritos escuros e linha de horizonte | partículas grandes de fumaça + detritos com física |
| 23–24,8 s | Volta | céu estrelado, cena volta e a poça fecha | ColorCorrection voltando |

Curva de energia: um único pico grande de mudança em 19,5 s (a explosão). O resto
sobe aos poucos: uma construção longa para um impacto só.

## O que serve de lição

- **Muda o mundo:** ColorCorrection e névoa trocam a cena inteira e "vendem" a escala.
- **Inversão de valor no clímax:** branco e roxo viram preto com anel aceso logo antes
  da explosão. É o contraste máximo, como o quadro vazio do Wind em q815.
- **Construção em camadas:** cada 2 a 3 s entra uma camada nova. A atenção não cai.

## Lacunas

Entraram em `lacunas.md`:
- chão espelhado;
- anel de UI no mundo (marcas de relógio);
- transição de tom de cena com volta garantida.
