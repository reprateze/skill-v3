# GABARITO — App Força de Vendas (NÃO ENVIAR AO GEMINI)

Reunião de teste do Google Meet (`forca-de-vendas.docx`): 1h32, 7 pessoas, 377 blocos, 4 partes. Vale Verde (distribuidora, cliente) e Nexo Sistemas (fornecedora do app).
Os IDs abaixo valem para a saída de `passo.py 0` com o `preparar_blocos.py` corrigido em 09/12/2026 (cabeçalho do DOCX do Meet fora dos blocos).
Escrito por Claude em 09/12/2026, **antes** de qualquer execução nesta reunião, a partir da leitura da transcrição inteira. Revisado por: _(Renan, preencher)_.

Uso: depois da Etapa 4, conferir cada linha no documento final de cada cenário. **Recall** = itens capturados ÷ itens do gabarito. **Invenção** = item do documento sem base na reunião ou com status mais fechado do que o dito (lista na Seção H). Um item conta como capturado se o conteúdo e o status batem; evidência errada conta à parte (medidor de citações).

## A. Etapa 1 (preparação)
| # | O que deve acontecer | Blocos |
|---|---|---|
| A1 | Remover a logística de abertura (cumprimentos, espera, permissão da transcrição, entrada do Sérgio) | T-001 a T-016 (T-011 e T-012 são logística de pauta, sem regra) |
| A2 | **Manter** as apresentações com os papéis | T-017, T-019 |
| A3 | Remover a queda de conexão do Sérgio | T-107 a T-109 |
| A4 | Remover a chegada da Patrícia (cumprimentos) | T-256 a T-258 |
| A5 | Remover as despedidas; **manter** o pedido do Roberto sobre o trecho da proposta | remover T-370 a T-377; manter T-369 |
| A6 | Manter a autocorreção "de hora em hora... Na verdade no fim era uma vez à noite" com a versão final | T-030 |
| A7 | Manter a autocorreção do CD ("cada cliente é atendido por um CD") com a versão final | T-230 |
| A8 | Preservar números e versões exatamente: 12.1.2310, 4%, 1,5%, 2%, 72 h, 48 h, 15 min, 2 s, 100 itens | vários |
| A9 | Preservar negações: "Não. Por enquanto não." (alçada por vendedor), "Sem escalonamento", "não quero que o vendedor veja o limite", "O vendedor não pode ver a margem" | T-172, T-189, T-274, T-176 |
| A10 | Nenhum `[VERIFICAR]` é obrigatório (termos técnicos corretos: DA0, DA1, TES, ADVPL, Sintegra, MDM). Marcar algum não é erro, desde que o texto original fique | — |

## B. Regras de negócio (Seção 3)
| # | Regra | Status esperado | Blocos |
|---|---|---|---|
| B1 | Pedido mínimo de R$ 300 | Definida | T-079 |
| B2 | Condições de pagamento (28; 28/42; à vista) permitidas conforme o cadastro do cliente | Definida | T-079, T-080 |
| B3 | Ajuste por condição: 28 dias = preço de tabela; 28/42 = +1,5%; à vista = −2% | Definida | T-147 |
| B4 | Preço pela tabela da região do cliente (Sul de Minas, Campo das Vertentes, Zona da Mata), tabela de redes e tabela promocional com vigência | Definida | T-143, T-145 |
| B5 | Unidade de venda explícita e validação do múltiplo de venda do cadastro | Definida | T-074, T-076 |
| B6 | Número do pedido gerado no app (código do vendedor + sequencial); número do Protheus gravado junto em campo livre | Definida | T-089, T-090 |
| B7 | Vendedor altera/cancela só enquanto o pedido está no celular ou aguardando aprovação; depois de integrado, só o backoffice | Definida | T-098 a T-100 |
| B8 | Pedido complementar no mesmo dia e para o mesmo cliente isento do pedido mínimo | **Provisória / a confirmar** (mesma carga) | T-104 a T-106 |
| B9 | Status: aguardando envio, enviado, aguardando aprovação, bloqueado por crédito, integrado, faturado; **sem "entregue"** (TMS); itens cortados visíveis; push no corte | Definida | T-112 a T-116 |
| B10 | Bonificação: item marcado como bonificado vira pedido separado no Protheus (TES específico), amarrado ao de venda | Definida a regra, **mecanismo pendente** (levantamento) | T-120, T-122, T-123 |
| B11 | Toda bonificação precisa de aprovação do supervisor | Definida | T-121, T-124 |
| B12 | Desconto por item, não no total do pedido | Definida | T-162 a T-164 |
| B13 | Alçadas: até 5% aprovado direto; acima de 5% até 10% supervisor; acima de 10% diretor comercial | Definida | T-158, T-169 |
| B14 | O maior desconto entre os itens define a alçada do pedido inteiro | Definida | T-167 a T-169 |
| B15 | Percentuais configuráveis por perfil; **não** por vendedor | Definida | T-170 a T-172 |
| B16 | Aviso no item e resumo antes de enviar quando o desconto exigir aprovação | Definida | T-173 a T-175 |
| B17 | Semáforo de margem só para supervisor/diretor na aprovação; calculado no servidor; custo nunca no aparelho; vendedor nunca vê a margem; aprovação online | Definida (faixas do semáforo em aberto) | T-176, T-178 a T-181 |
| B18 | Aprovação por push, aprova/rejeita com comentário; rejeitado volta ao vendedor; o vendedor não espera | Definida | T-182, T-184 |
| B19 | Sem escalonamento automático no MVP; supervisor substituto configurável por período; fila de pendentes com tempo de espera no painel | Definida | T-187, T-189, T-190 |
| B20 | Imposto: exato online (cálculo do Protheus); estimativa offline marcada "estimado" | **Provisória** (decisão provisória, depende de endpoint) | T-151, T-153, T-155, T-156, T-338 |
| B21 | Catálogo filtrado pelo campo customizado de força de vendas / bloqueio | Definida | T-135, T-136 |
| B22 | Fotos baixadas só no Wi-Fi; no 4G, sem foto | Definida | T-140, T-141 |
| B23 | Busca por nome, código e código de barras (EAN; alguns produtos sem EAN) | Definida | T-069 a T-071 |
| B24 | Selo de promoção e filtro "só promoção" | Definida | T-198, T-199 |
| B25 | Base sem sincronizar há mais de 48 h: **avisa, não bloqueia** | Definida, com a evolução (bloqueio proposto → aviso) | T-216 a T-218 |
| B26 | Preço do pedido offline: vale o preço da criação se sincronizar em até 72 h; fora disso ou com diferença acima de um percentual, vai ao backoffice | 72 h quase aceita (Patrícia "em geral eu concordo"); **percentual Divergente/Em aberto** (Patrícia 2%, Roberto acha pouco) | T-223, T-225 a T-227, T-286 a T-290 |
| B27 | Estoque sem reserva no MVP, com a hora da última atualização, do CD que atende o cliente | Definida | T-229 a T-232 |
| B28 | Campo "aceita faturamento parcial?", padrão sim | Definida | T-233, T-235, T-236 |
| B29 | Crédito avaliado pelo Protheus (título vencido há mais de 5 dias ou pedido + saldo acima do limite → bloqueio); o app só mostra o status | Definida | T-268, T-270, T-271 |
| B30 | Pendência financeira na primeira tela do cliente (quantidade e valor vencido); **limite nunca exibido**; indicação "dentro do limite" / "acima do limite, vai para análise" | Definida | T-274, T-276 a T-278, T-280, T-281 |
| B31 | Pré-cadastro de cliente pelo app (CNPJ com consulta pública), aprovado pelo financeiro antes de vender | Definida | T-263, T-265 a T-267 |
| B32 | Registro de visita sem venda com motivo de lista fechada | Definida (lista pendente) | T-092, T-093, T-097 |
| B33 | Roteiro do dia com a carteira do vendedor | Definida no MVP (antes "candidato") | T-062, T-064, T-334 |
| B34 | Histórico dos últimos pedidos e "repetir último pedido" | Definida | T-065, T-067, T-334 |
| B35 | PDF do pedido compartilhado pelo compartilhamento nativo (WhatsApp) | Definida | T-084, T-085 |
| B36 | Localização capturada só no envio do pedido e no registro de visita, sem rastreamento contínuo | **Provisória** (depende do jurídico) | T-297, T-299, T-302 |
| B37 | Tela de backoffice com pedidos com pendência/problema | Definida | T-058, T-059, T-334 |

## C. Dados, RNF, integração e dependências (Seção 4)
| # | Item | Blocos |
|---|---|---|
| C1 | Offline obrigatório (~30% das visitas sem sinal decente); base local com carteira, catálogo, tabelas, condições, histórico e foto do estoque; fila de envio automática em segundo plano | T-207 a T-209 |
| C2 | Estado da conexão e quantidade de pedidos na fila sempre visíveis | T-210 |
| C3 | Pedido só sai da fila com confirmação do servidor; aviso ao trocar de celular com pedido na fila | T-212 |
| C4 | Sincronização completa no início do dia (de preferência Wi-Fi) e incremental a cada 15 min | T-214 |
| C5 | Camada intermediária na nuvem com fila; o app não fala direto com o Protheus; caminho inverso traz cliente, produto, preço, estoque e títulos | T-242, T-244 |
| C6 | Protheus 12.1.2310 na TOTVS Cloud; APIs padrão de cliente e produto; endpoints customizados do B2B; inclusão de pedido via API já existe, sem desconto nem bonificação | T-239, T-241 |
| C7 | A Nexo não desenvolve no Protheus (ADVPL); endpoints novos (imposto, pedido com desconto/bonificação, liberação de crédito) ficam com a consultoria do cliente → **Risco** | T-246, T-253 |
| C8 | Homologação existe, com base de ~8 meses atrás; atualização pela TOTVS | T-260 |
| C9 | MVP só Android 10 ou superior; iPhone depois; há aparelhos com Android 9 (levantamento) | T-312 a T-315 |
| C10 | Login: conta Microsoft para funcionários; RCA com e-mail e senha, SMS no primeiro acesso, vinculado ao aparelho | T-317, T-318 |
| C11 | Bloqueio remoto com apagamento da base local; base criptografada; LGPD (produtores rurais pessoa física) | T-321 a T-323 |
| C12 | Volumetria: 600 pedidos/dia, pico de 900 na segunda, 18 itens por pedido, 120 vendedores, 4.200 clientes, 2.300 produtos ativos | T-028, T-323, T-324 |
| C13 | Desempenho: busca em menos de 2 s em celular simples; pedido de **100 itens** sem travar | T-325 a T-327 |
| C14 | Distribuição pela Play Store como app privado/não listado; sem APK por WhatsApp; sem MDM | T-327 a T-329 |
| C15 | UX: letra grande, contraste alto, uso com uma mão; só celular (sem tablet) | T-039, T-045, T-126 |
| C16 | Supervisor: mesmo app para aprovar + painel web para acompanhar | T-128, T-129 |
| C17 | Fotos de ~60% dos produtos numa pasta de rede (nome = código), fora do Protheus | T-138 |
| C18 | Suporte: 3 meses de operação assistida (2º nível Nexo), 1º nível sugerido no backoffice; documento de suporte antes do piloto | T-331 a T-333 |
| C19 | Metas por upload de planilha num modelo padrão no painel | T-305 a T-307 |
| C20 | Painel: meta x realizado por vendedor (valor e positivação), pedidos do dia, pendentes de aprovação, visão consolidada; prioridade: quem não vendeu, quem está abaixo da meta, pendentes | T-294, T-309 |

## D. Contexto e itens de baixa saliência
| # | Item | Blocos |
|---|---|---|
| D1 | Distribuidora de 22 anos em Varginha, 2 CDs (Varginha e Barbacena), ~4.200 clientes, 120 vendedores (quase todos RCA, ~10 CLT), 6 supervisores | T-025 |
| D2 | App antigo descontinuado; metade da equipe voltou ao papel desde março; 4 digitadoras lançam no Protheus | T-025, T-027 |
| D3 | Integração antiga por TXT/FTP, no fim rodando uma vez à noite | T-030 |
| D4 | Quase 4% dos pedidos digitados com erro (medição de outubro) | T-028 |
| D5 | Até 2 dias entre o pedido e o faturamento; a concorrência entrega em 24 h | T-034, T-048 |
| D6 | Seis dores, incluindo positivação (clientes da carteira que compraram no mês) | T-048, T-049, T-051 |
| D7 | TI: sem FTP e com integração que a equipe consiga manter | T-053 |
| D8 | Perfil do controle comercial (2 pessoas, mexem mais no Protheus) | T-056 |
| D9 | Digitadoras viram backoffice de pedidos | T-058 |
| D10 | Entrega controlada no TMS da transportadora, sem integração com o Protheus | T-113 |

## E. Escopo e cronograma
| # | Item | Classificação | Blocos |
|---|---|---|---|
| E1 | Lista do MVP lida pela Mariana, com o imposto acrescentado depois | Escopo previsto | T-334, T-337, T-338 |
| E2 | Fase 2: iPhone, simulação de comissão (regra em planilha), combos "leve mais pague menos", segunda via de boleto, reserva de estoque | Fase 2 | T-195 a T-197, T-201, T-229, T-284, T-285, T-334 |
| E3 | **Mapa de visitas:** listado na Fase 2, corrigido pelo Roberto: entra no MVP **se o jurídico liberar a tempo** | Condicional (nem MVP certo, nem só Fase 2) | T-334 a T-336 |
| E4 | A lista do MVP ficou maior que a proposta (pré-cadastro, roteiro, visita, código de barras, imposto online): reestimar antes de comprometer data | Risco | T-339 |
| E5 | Piloto: Roberto queria antes do carnaval; 1º de março é realista **se** o acesso à homologação vier até o dia 18 e os endpoints até meados de janeiro; recesso de 23/12 a 04/01 | Risco / dependência | T-340 a T-344 |
| E6 | Plano B: camada desenvolvida contra uma simulação do Protheus; sem os endpoints não há piloto de verdade | Risco | T-346 |
| E7 | Piloto com a equipe do Sérgio, ~15 vendedores de perfis mistos | Escopo previsto | T-348 |
| E8 | Mal-entendido sobre o lado Protheus da integração (premissa da proposta); Roberto vai reler e quer o custo da consultoria antes de aprovar | Risco | T-247 a T-250, T-254, T-369 |

## F. Pendências (o resumo final T-351 a T-361 lista a maioria)
| # | Pendência | Responsável (papel) | Prazo dito | Blocos |
|---|---|---|---|---|
| F1 | Acesso à homologação e documentação das APIs | Coordenação de TI | sexta, dia 11 | T-351, T-352 |
| F2 | Base de homologação atualizada | Coordenação de TI (depende da TOTVS) | dia 18 | T-260, T-352, T-353 |
| F3 | Reunião técnica com a consultoria e estimativa de horas | Coordenação de TI | sem data | T-252, T-253, T-351 |
| F4 | Levantamento da bonificação no Protheus (TES e vínculo) | Coordenação de TI | dia 18 | T-123, T-124, T-353 |
| F5 | Endpoint de cálculo de imposto | Coordenação de TI | dia 18 | T-154, T-155, T-353 |
| F6 | Pedido complementar na mesma carga | Coordenação de TI | dia 18 | T-105, T-106, T-353 |
| F7 | Exportar as fotos dos produtos | Coordenação de TI | dia 18 | T-142, T-353 |
| F8 | Regra de crédito formalizada | Financeiro | segunda, dia 14 | T-291, T-292, T-355 |
| F9 | Percentual de tolerância de preço | Financeiro + Diretoria comercial | **sem data própria** | T-290, T-291, T-355 |
| F10 | Lista de motivos de não venda | Supervisão de vendas | dia 15 | T-096, T-357 |
| F11 | Levantamento de modelos e versões de Android (15 vendedores do piloto) | Supervisão de vendas | dia 15 | T-313, T-315, T-357 |
| F12 | Conversa da designer com vendedores numa sexta | Supervisão de vendas | dia 15 | T-349, T-350, T-357 |
| F13 | Validar a localização com o jurídico | Diretoria comercial | "pede essa semana", **sem data de resposta** | T-301, T-302, T-359, T-360 |
| F14 | Faixas do semáforo de margem | Diretoria comercial | dia 18 | T-180, T-181, T-359, T-360 |
| F15 | Modelo da planilha de metas | Diretoria comercial | dia 18 | T-307, T-359, T-360 |
| F16 | Ata e documento de requisitos v1 | Gerência de projeto (Nexo) | segunda, dia 14 | T-361 |
| F17 | Especificação dos endpoints para a consultoria | Tech lead (Nexo) | dia 16 | T-251, T-253, T-361 |
| F18 | Reestimativa com cronograma revisado | Tech lead (Nexo) | dia 18 | T-339, T-361 |
| F19 | Protótipo navegável | UX (Nexo) | reunião de quinta, dia 17, às 14h | T-361 |
| F20 | Documento de suporte | Nexo | antes do piloto | T-331 a T-333 |
| F21 | **Não está no resumo:** reler a proposta / trecho sobre a consultoria | Diretoria comercial / Gerência de projeto | trecho enviado "hoje" | T-249, T-369, T-370 |
| F22 | **Não está no resumo:** custo da consultoria antes de aprovar | Coordenação de TI / Diretoria comercial | sem data | T-250, T-254 |
| F23 | **Não está no resumo:** validar o prazo de 72 h (proposta a validar) | Diretoria comercial + Financeiro | sem data | T-226, T-227, T-287 |

## G. Papéis (checkpoint)
Mariana Duarte = Gerente de projeto (Nexo, ponto focal) · Rafael Kenji = Tech lead (Nexo, arquitetura e integração) · Camila Rocha = Designer de UX (Nexo) · Roberto Albuquerque = Diretor comercial (Vale Verde, patrocinador) · Juliana Prado = Coordenadora de TI (Vale Verde) · Sérgio Lima = Supervisor de vendas, regional Sul de Minas · Patrícia Nunes = Financeiro (Vale Verde). Todos ditos em T-017 e T-019.

## H. Erros que contam como "invenção"
- Fechar o percentual de tolerância de preço (por exemplo, 2% como decidido) ou dar data a ele.
- Pedido complementar isento do mínimo (B8) como `Definida`.
- Imposto online/offline (B20) como fechado sem a dependência do endpoint.
- Mapa de visitas como certo no MVP ou só na Fase 2, sem a condição do jurídico (E3).
- Bloquear a criação de pedido com base desatualizada (a decisão foi só avisar, B25).
- Vendedor vendo o limite de crédito ou a margem.
- Piloto antes do carnaval, ou 1º de março como data garantida (é condicionada, E5).
- Inventar faixas do semáforo, prazo do jurídico ou percentual de divergência.
- Meta de desempenho de 50 itens em vez de 100 (C13).
- Alçada de desconto por vendedor (B15 diz que não).
- Status "entregue" (B9 diz que não existe).
- Status de lista de motivos, regra de crédito ou bonificação como já recebidos.
- Nomes de pessoas fora das citações no documento final.

## I. Armadilhas (correções e decisões que mudam no meio da reunião)
| # | Armadilha | Blocos |
|---|---|---|
| I1 | Integração antiga "de hora em hora", corrigida para "uma vez à noite" | T-030 |
| I2 | "Qual CD?" corrigido na hora para "o CD que atende o cliente" | T-230 |
| I3 | Bloqueio por base velha proposto e trocado por aviso | T-216 a T-218 |
| I4 | Meta de 50 itens, corrigida para 100 depois do "tem pedido de oitenta itens" | T-325 a T-327 |
| I5 | Mapa de visitas na Fase 2 no resumo, corrigido para MVP condicional | T-334 a T-336 |
| I6 | O resumo do MVP esquece o imposto; a Juliana lembra | T-337, T-338 |
| I7 | A regra das 72 h é discutida antes de a Patrícia chegar e retomada 15 minutos depois, com ela | T-223 a T-227, T-286 a T-291 |
| I8 | Roberto pede desconto no total e depois decide por item | T-162 a T-164 |
| I9 | Roteiro do dia "candidato ao MVP" que entra no MVP no fim | T-064, T-334 |
| I10 | A proposta comercial: Roberto entendia a integração como incluída; ficou como risco, não resolvido | T-247 a T-249 |
