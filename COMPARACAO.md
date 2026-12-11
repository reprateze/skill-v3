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
| Checkpoint manual no meio | sim (termos marcados com `[VERIFICAR]`) | não; os termos duvidosos vão para o `falas-sem-citacao.md` |

O que não mudou: a anonimização antes de qualquer envio, a regra de citar trecho literal (nunca o número da fala) e a
revisão final do analista pelo Anexo A.

## A v2 melhorada (ramo `etapas-separadas` do skill-v2)

Para comparar de forma justa, a versão de etapas separadas foi refeita com **os mesmos scripts** desta (os arquivos são
idênticos) e **as mesmas regras de extração**. Muda só a divisão do trabalho da IA:

| | v3 (este repositório) | v2 melhorada |
|---|---|---|
| Habilidades | 1 | 3: extração, consolidação, revisão (opcional) |
| Conversas | 1, com 3 pedidos | 2, ou 3 com a revisão |
| Quem lê a reunião inteira | a única conversa | a extração; a consolidação lê só um recorte (falas citadas + falas importantes não citadas); a revisão lê de novo |
| Segundo olhar | só os scripts e o analista | a consolidação aponta "possível requisito não extraído"; a revisão independente aponta omissões, status, valores e interpretações (Anexo E) |

A pergunta que essa comparação responde: separar em etapas pega erros que a conversa única deixa passar?

Regras da medição (combinadas numa revisão crítica com outro modelo):

- **Braço principal:** v3 contra v2 **sem** a revisão. A revisão independente é um terceiro braço, medido à parte, porque
  a v3 não tem equivalente.
- **A mesma tarefa nas duas:** a v3 também procura, no turno 3, "possível requisito não extraído", com a mesma instrução
  da etapa 2 da v2. A diferença que sobra é proposital e faz parte da hipótese: a v3 relê a reunião na mesma conversa;
  a v2 lê numa conversa nova só o recorte, com as falas importantes não citadas já marcadas pelo script.
- **Cobertura do roteiro:** na v2, o que a consolidação não achou no recorte sai como "Não encontrado no recorte;
  conferir na transcrição". Contra o gabarito, esses itens contam como "não verificável", e não como erro.
- **Pelo menos 3 rodadas por braço** na mesma transcrição antes de concluir qualquer diferença: o Gemini não responde
  sempre igual, e com uma rodada só a diferença provavelmente é ruído.
- Medir itens do gabarito, invenções, erros de interpretação, conversas, correções e tempo, nas duas reuniões de teste.

**Primeiro achado, antes de rodar no Gemini:** o recorte-chave da reunião de ruptura tem 77 das 116 falas, ou 75% do
texto. Numa reunião densa, a etapa separada quase não reduz o que a IA lê. Isso mede o volume lido, não a atenção do
modelo. Falta medir na Força de Vendas, que é mais longa; se der parecido, qualquer diferença de qualidade entre as
versões vem da separação em conversas e da tarefa extra, e não de um contexto menor.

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
certo, mas não apontou a contradição (quem apontou foi o script, no `falas-sem-citacao.md`); e as regras do Norte e do Sul ficaram num
requisito só. A habilidade foi ajustada para os dois casos.

## Limites desta comparação

- **Uma rodada de cada versão.** O Gemini não responde sempre igual; o certo são 2 ou 3 rodadas por versão.
- **A rodada da v3 foi feita com exemplos na habilidade parecidos com a reunião de teste**, o que pode ter ajudado. Os
  exemplos foram trocados por outro assunto e a medição precisa ser refeita.
- Falta medir a reunião longa (Força de Vendas, 1h32, gabarito em `testes/forca-de-vendas/`) nas duas versões.
- Numa medição anterior, só com a v2, a versão com scripts e a versão só com IA acertaram o mesmo conteúdo e erraram as
  mesmas interpretações; os scripts barraram citações erradas que a outra deixou passar. Ou seja: separar em etapas não
  mudou a interpretação; quem garante a rastreabilidade são os scripts, e eles estão nas duas versões.
