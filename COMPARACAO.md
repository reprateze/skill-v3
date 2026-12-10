# skill-v2 x skill-v3

As duas versões fazem a mesma coisa: transformam a transcrição de uma reunião do Google Meet num documento de
levantamento de requisitos, com cada item ligado à fala que o sustenta. A diferença é quanto trabalho fica com a IA.

| | skill-v2 (etapas separadas) | skill-v3 (uma conversa) |
|---|---|---|
| Habilidades no Gemini | 6 (preparação, extração, extração por partes, reconciliação, consolidação, documento) | 1 (`requisitos-extracao`) |
| Conversas por reunião | cerca de 7 | 1, com 3 pedidos |
| Quantas vezes a IA lê a reunião | uma por etapa (preparação, extração e recortes depois) | uma |
| Limpeza da transcrição | IA, por partes de 20 minutos | script, só ruído certo, listado em `limpeza.md` |
| Conferência das citações | script | script (mais checagens de coerência) |
| Montagem do documento | IA | script, a partir do JSON já conferido |
| Checkpoint manual no meio | sim (termos marcados com `[VERIFICAR]`) | não; os termos duvidosos vão para `revisao.md` |

O que não mudou: a anonimização antes de qualquer envio, a regra de citar trecho literal (nunca o número da fala) e a
revisão final do analista pelo Anexo A.

## Resultados medidos

Reunião de teste "Painel de Ruptura de Estoque" (fictícia, 37 minutos, gabarito com 46 itens em `testes/reuniao-ruptura/`),
Gemini Pro no navegador.

| | skill-v2 (09/12/2026) | skill-v3 (10/12/2026) |
|---|---|---|
| Itens do gabarito encontrados | 46 de 46 | 44 completos e 2 parciais |
| Itens inventados | 0 | 0 |
| Erros de citação no documento final | 0 | 0 |
| Voltas de correção | 0 | 0 |
| Conversas no Gemini | 7 | 1 |

Os dois parciais da v3: a recapitulação do fim da reunião repetiu um valor já corrigido ("90 dias") e a IA manteve o valor
certo, mas não apontou a contradição (quem apontou foi o script, na `revisao.md`); e as regras do Norte e do Sul ficaram num
requisito só. A habilidade foi ajustada para os dois casos.

## Limites desta comparação

- **Uma rodada de cada versão.** O Gemini não responde sempre igual; o certo são 2 ou 3 rodadas por versão.
- **A rodada da v3 foi feita com exemplos na habilidade parecidos com a reunião de teste**, o que pode ter ajudado. Os
  exemplos foram trocados por outro assunto e a medição precisa ser refeita.
- Falta medir a reunião longa (Força de Vendas, 1h32, gabarito em `testes/forca-de-vendas/`) nas duas versões.
- Numa medição anterior, só com a v2, a versão com scripts e a versão só com IA acertaram o mesmo conteúdo e erraram as
  mesmas interpretações; os scripts barraram citações erradas que a outra deixou passar. Ou seja: separar em etapas não
  mudou a interpretação; quem garante a rastreabilidade são os scripts, e eles estão nas duas versões.
