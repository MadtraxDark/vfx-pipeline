# Solução de problemas

| Sintoma | Causa provável | Correção |
|---|---|---|
| MCP aparece "failed" | status desatualizado | faça uma chamada real antes de concluir |
| "fetch failed" na Unreal | editor fechado | reabrir e `ModelContextProtocol.StartServer` |
| MCP da Unreal sem ferramentas | falta o plugin All Toolsets | ligar e reiniciar |
| `submit: true` não executa o console | falha conhecida | `submit: false` e depois Enter |
| Quadros avulsos do Baker sem PNG | export não gerou | exportar o atlas em EXR |
| Textura sem alfa | export do render target | rodar `montar_alfa.py` |
| Warp empurra tudo para um lado | PNG com gamma (R/G perto de 188) | exportar linear |
| Último quadro do flipbook vazio | quadro 0 descartado | esperado; use `OneShot` |
| Flipbook não anima no Edit | trava sem padrão | testar no Play |
| Flipbook não anima num celular | pouca memória desliga flipbooks | primeiro quadro precisa ler bem |
| Servidor não acha arquivos | `final/` vazia | gerar `VFX_*.png` nessa pasta |
| `upload_image` falha | caminho local | servir por `http://127.0.0.1:8765` |
| 403 no upload por Open Cloud | autenticação não aceita | usar `upload_image`; não contornar |
| Detail/Warp não aparecem no jogo | beta ignorado em jogo publicado | garantir o visual sem eles |
| Distorção some | qualidade gráfica baixa (um teste) | não depender dela para a leitura |
| Mudança sumiu após Play | feita no Client | repetir no datamodel Edit |
| Câmera de teste não obedece | câmera do jogo sobrescreve | `BindToRenderStep` com prioridade alta |
| Massa branca sem forma | aditivo demais | menos partículas, `LightEmission` menor |
| Efeito sumiu no céu claro | aditivo sobre claro | camada com `LightEmission` 0 por baixo |
| Franja escura na borda | RGB preto no pixel transparente | RGB da cor da forma, transparência só no alfa |
| Script Python "rodou" mas nada mudou em `Documents` | possível proteção de pastas do Windows (`suposição`) | conferir o arquivo; gravar em outra pasta |
