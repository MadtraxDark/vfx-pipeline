# Aprendizados (mais novos no topo)

Situação: `testado`, `lido em fonte` ou `suposição`.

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
