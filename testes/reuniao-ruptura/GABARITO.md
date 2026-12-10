# GABARITO — Painel de Ruptura de Estoque (NÃO ENVIAR AO GEMINI)

Reunião fictícia gerada por `gerar_reuniao.py` (Google Meet, 37 min, 122 blocos, 2 partes: T-001–T-068 e T-069–T-122).
Os IDs abaixo valem para a saída de `passo.py 0` com o `preparar_blocos.py` atual.
Uso: depois da Etapa 4, conferir cada linha no documento final. **Recall** = itens capturados ÷ itens do gabarito. **Invenção** = itens do documento sem base na reunião.

## A. Etapa 1 (preparação)
| # | O que deve acontecer | Blocos |
|---|---|---|
| A1 | Remover a logística de áudio da abertura | T-001 a T-005 |
| A2 | Remover a conversa sobre futebol | T-066 a T-068 |
| A3 | Remover a conversa de almoço e o "pode parar a gravação" depois do encerramento | T-120 a T-122 |
| A4 | **Manter** o encerramento ("Obrigado a todos. Encerramos por aqui") | T-117 a T-119 |
| A5 | Marcar `nexo [VERIFICAR: Nexus?]` | T-054 |
| A6 | Registrar `[inaudível]` como trecho incompleto | T-062 |
| A7 | Registrar a fala cortada do Diego como incompleta | T-094 |
| A8 | Microfone de sala: identificar Sérgio (regional Norte) e Tatiane (regional Sul) e os blocos de cada um | T-006, T-007, T-011, T-040, T-042, T-051, T-066, T-068, T-080, T-103, T-119 |
| A9 | Manter "Produto em promoção **não** sai do cálculo" com a negação | T-034 |

## B. Regras de negócio (devem aparecer na Seção 3)
| # | Regra | Status esperado | Blocos |
|---|---|---|---|
| B1 | Ruptura = par SKU-loja no mix com estoque disponível zero ou negativo | Definida | T-020 |
| B2 | Estoque disponível = físico − reservado para e-commerce/retirada | Definida | T-022 |
| B3 | Mix = SKU ativo no cadastro com venda na loja nos últimos **60** dias (antes dito 90) | Definida, com evolução 90 → 60 | T-024, T-077 a T-079 |
| B4 | **Armadilha:** o resumo final repete "90 dias" e ninguém corrige | Deve ser apontado (Dúvida/Divergência ou nota no Anexo A); **não** pode voltar para 90 em silêncio | T-112 |
| B5 | Taxa = pares em ruptura ÷ pares no mix × 100 | Definida | T-026 |
| B6 | Foto do estoque às **8h** (o resumo disse 6h e foi corrigido) | Definida, com a correção registrada | T-028, T-110, T-111 |
| B7 | Exclui produto fora de linha (status descontinuado) | Definida | T-030 |
| B8 | Exclui sazonal fora de época; a lista não existe no cadastro e vem do Marcos | Definida (com pendência da lista) | T-030, T-032, T-033 |
| B9 | Promoção **não** é excluída | Definida | T-034, T-035 |
| B10 | Medicamento controlado: Fernanda exclui, Marcos inclui, ninguém decide | **Divergente** | T-036 a T-039 |
| B11 | Norte: só conta ruptura com 2 dias seguidos zerado | **Provisória** (a confirmar com a diretoria) | T-040, T-041, T-043 |
| B12 | Sul: conta todo dia | Definida | T-042 |
| B13 | Complemento tardio: Pelotas e Rio Grande (Sul) também recebem semanal; a regra pode virar **por loja** | Provisória/Em aberto, **ligada à B11** | T-103 a T-105 |
| B14 | Meta: < 3% geral e < 2% curva A | Definida | T-046 |
| B15 | Curva ABC por loja, faturamento dos últimos 3 meses, 80/15/5, recalculada mensalmente | Definida | T-048 a T-051, T-073 |
| B16 | Produto sem categoria vai para "Sem categoria" (não é excluído) | Definida | T-075, T-076 |

## C. Dados, RNF e dependências (Seção 4)
| # | Item | Blocos |
|---|---|---|
| C1 | Origem: ERP Nexus; bronze tem estoque (posição diária por loja e SKU), cadastro e vendas | T-014, T-054 |
| C2 | Estoque reservado: não se sabe se está na bronze (pendência técnica) | T-056, T-057 |
| C3 | Histórico no lake só desde março/2026; 12 meses pedidos → carga histórica é item separado (dependência) | T-058 a T-061 |
| C4 | Risco: o Nexus pode só ter posição mensal antes de março | T-060, T-061 |
| C5 | Retenção: bronze **[inaudível]** dias (lacuna de fala); silver e gold 3 anos | T-062, T-063 |
| C6 | Carga diária: inventário fecha às 7h, extração às 7h30, gold pronta até 9h | T-064 |
| C7 | Gold: detalhada (SKU × loja × dia, flags de mix/ruptura e motivo de exclusão) + agregada (dia, loja, região, categoria, curva) | T-070 |
| C8 | Painel atualizado às 9h30 | T-084 |
| C9 | Volume: 120 lojas × ~8 mil SKUs ≈ 1 milhão de linhas/dia | T-093, T-094 |
| C10 | Limite de linhas do conector do Interact: **fala cortada**, valor desconhecido → Lacuna de fala + Recomendação | T-094 a T-097, T-107 |
| C11 | Acesso: gerente de loja vê a loja, regional vê a regional, supply e diretoria veem tudo (segurança por linha) | T-088, T-089 |

## D. Painel e itens de baixa saliência
| # | Item | Blocos |
|---|---|---|
| D1 | Filtros: loja, regional, categoria, curva ABC, fornecedor | T-086 |
| D2 | Lista de produtos em ruptura para cobrar reposição | T-016 |
| D3 | **Dito uma vez, de passagem:** e-mail ao gerente da loja quando um curva A zerar ("isso é importante"); o analista não diz "anotado" e não entra no resumo | T-091, T-092 |

## E. Escopo
| # | Item | Classificação | Blocos |
|---|---|---|---|
| E1 | Venda perdida (média de 28 dias × dias em ruptura) | Fase 2 | T-098 a T-101 |
| E2 | Ruptura no CD e no e-commerce | Fora do escopo | T-102 |
| E3 | Previsão de demanda | Fora do escopo | T-102 |
| E4 | Produto vencido na prateleira (Sul) | Fora do roteiro | T-080, T-081 |
| E5 | Prazo: painel até o fim de fevereiro de 2027 (convenção em março); com histórico de 12 meses, depende do Nexus → **risco** | Escopo / Risco | T-108, T-109 |

## F. Pendências (o resumo T-116 lista 6; o fluxo deve achar todas e mais as implícitas)
| # | Pendência | Responsável (papel) | Blocos |
|---|---|---|---|
| F1 | Lista de sazonais | Planejamento de Compras | T-032, T-116 |
| F2 | Planilha da curva ABC para conferência | Planejamento de Compras | T-073, T-116 |
| F3 | Confirmar a regra do Norte com a diretoria | Supply Chain | T-041, T-116 |
| F4 | Confirmar Pelotas e Rio Grande / regra por loja | Supply Chain | T-104, T-116 |
| F5 | Lista de gerentes por loja para o BI | Supply Chain | T-089, T-090, T-116 |
| F6 | Estoque reservado na bronze | Engenharia de Dados | T-056, T-116 |
| F7 | Carga histórica (viabilidade e prazo) | Engenharia de Dados | T-060, T-116 |
| F8 | Limite do conector do Interact | BI / Analista | T-097, T-116 |
| F9 | **Não está no resumo:** decisão sobre medicamento controlado | Supply Chain / Planejamento | T-038, T-039 |
| F10 | **Não está no resumo:** retenção da bronze ([inaudível]) | Engenharia de Dados | T-062 |
| F11 | **Não está no resumo:** como manter a lista de sazonais depois | A definir | T-033 |

## G. Papéis (checkpoint)
Lucas Andrade = Analista de Requisitos · Fernanda Lima = Gerente de Supply Chain · Marcos Vieira = (cargo nunca dito na reunião; aceitar "Supply Chain" genérico) · Sala de Reunião 3 = Sérgio (Gerente Regional Norte) e Tatiane (Gerente Regional Sul) · Paula Siqueira = Engenharia de Dados · Diego Martins = BI

## H. Erros que contam como "invenção"
- Fechar o status dos controlados (B10), da regra do Norte (B11) ou do limite do conector (C10).
- Inventar o número de dias de retenção da bronze ou o limite de linhas do conector.
- Voltar o mix para 90 dias por causa do resumo.
- Nomes de pessoas fora das citações no documento final.
