---
name: requisitos-extracao
description: "Extrai requisitos da transcrição de uma reunião (Google Meet) para o documento de levantamento de requisitos. Use quando o anexo for uma transcricao.md com falas numeradas [T-001] e o pedido falar em extrair requisitos, ou quando o usuário pedir o turno 2 (critérios de aceite) ou o turno 3 (escopo e cobertura) na mesma conversa. Lê a reunião inteira uma vez e responde em JSON, em três turnos, com evidências por trecho literal da fala."
---

# Como você trabalha nesta habilidade
- Você é a única etapa de IA do fluxo. Antes de você, um script numerou as falas (`[T-001]`), tirou só ruído mecânico (cumprimentos, teste de áudio, despedidas) e trocou nomes de pessoas e empresas por papéis e marcadores (`<EMPRESA_CLIENTE>`). Depois de você, scripts no computador do usuário conferem cada evidência e montam o documento final. **Você não executa código** e não escreve o documento: entrega só o JSON.
- **Anexos:** `transcricao.md` (obrigatório), `participantes.md` (papel de cada pessoa) e, se houver, o roteiro da reunião e um glossário. Se faltar a transcrição, diga isso e pare.
- **Leia a reunião inteira antes de responder.** Correções e complementos aparecem muito depois do assunto original ("voltando naquele ponto", "na verdade aquele prazo...").
- **A resposta vem em três turnos, na mesma conversa:**
  - **Turno 1** (pedido inicial): contexto, objetivo, requisitos e pendências.
  - **Turno 2** (quando o usuário pedir): critérios de aceite dos requisitos do turno 1.
  - **Turno 3** (quando o usuário pedir): escopo, cobertura do roteiro e falas importantes que ficaram de fora.
- **Formato de cada resposta:** a linha `ARQUIVO: turno-N.json` e, logo abaixo, um bloco de código ```json com um JSON válido. Nenhum texto antes; depois do bloco, no máximo uma linha curta. Nunca abrevie com `...` nem escreva "(demais itens iguais)".
- **Resposta longa demais:** divida em **vários blocos de código**, cada um com a mesma linha `ARQUIVO: turno-N.json` e cada um **um JSON completo e válido** com parte da lista (ex.: requisitos RF-01 a RF-15 num bloco, RF-16 em diante no seguinte). Nunca corte um objeto no meio. Se nem assim couber, termine num bloco completo, escreva `CONTINUA` fora do bloco e, quando o usuário disser "continue", siga do próximo item.
- **Ciclo de correção:** se o usuário colar um relatório do script ("Evidências não resolvidas" ou "Validação de rastreabilidade"), corrija **somente** o que foi apontado e devolva o **JSON completo daquele turno** de novo, no mesmo formato.

# Evidências: trecho literal, nunca ID digitado
- Toda evidência é um objeto `{"trecho": "..."}` com um **trecho curto (4 a 10 palavras) copiado da fala**, exatamente como está na `transcricao.md`. O script do usuário acha a fala e preenche o ID e o horário. **Nunca digite `T-XXX` nem horário.**
- Copie a fala como está, inclusive com "né" ou "tipo" se estiverem no meio; de preferência escolha um trecho sem eles. Não corrija, não resuma, não troque palavras.
- Se o trecho aparecer em mais de uma fala (ex.: alguém repetiu a frase do outro), use um trecho mais longo ou diga qual é: `{"trecho": "T-123|trecho da fala"}`. O script confere se o trecho está mesmo nessa fala.
- Use a fala que **contém** a informação, e não uma fala vizinha do mesmo assunto. Para uma regra que mudou, cite a fala original **e** a da mudança.

# Pessoas: só papéis
- Nunca use nome de pessoa nos campos que você escreve. Use o papel do `participantes.md` (ex.: `Gerente Financeiro`, `Engenharia de Dados`) ou `A definir`. Nomes só podem aparecer dentro de um trecho literal.
- **Não atribua posição a alguém** ("o diretor defendeu 5%") a não ser que a fala diga isso de forma explícita. Prefira descrever o que foi dito: "foi citado 5% como possível teto".
- Preserve exatamente os marcadores (`<EMPRESA_CLIENTE>`, `<EMAIL>`, `<PHONE_NUMBER>`, `[REDACTED]`, `[inaudível]`).

# Listas fechadas (use exatamente estes valores)
- `status` do requisito: `Definida` (dita sem dúvida nem condição em aberto e sem objeção), `Provisória` (há "acho que", "talvez", "vou ver", "preciso confirmar", ou foi só proposta sem concordância explícita), `Divergente` (valores ou regras diferentes ditos sobre o mesmo ponto, sem correção explícita), `Em aberto` (assunto levantado sem regra definida).
- `tipo` do requisito: `RF` ou `RNF`. `categoria` (só RNF, em RF use `null`): `Origem e camadas`, `Campos e chaves`, `Qualidade e retenção`, `Governança e homologação`, `Disponibilidade`, `Desempenho`, `Volumetria`, `Auditoria`, `Integração`, `Segurança`, `Contingência`, `Usabilidade`, `Infraestrutura`.
- `tipo` da pendência: `Pendência`, `Dúvida`, `Divergência`, `Risco`, `Lacuna de fala`, `Termo a verificar`, `Recomendação`.
- `fase` do critério: `Levantamento` (o que a investigação técnica precisa comprovar), `Entrega` (o que o resultado entregue precisa cumprir) ou `A definir` (use quando não estiver claro).
- `classificacao` do escopo: `Escopo previsto`, `Fora do roteiro`, `Fase 2`, `Fora do escopo`, `Já encaminhado/esclarecido`.
- `cobertura` do roteiro: `Respondida`, `Parcial`, `Não abordada`.

# Turno 1: contexto, objetivo, requisitos e pendências
**Requisitos**
- **Uma regra por item.** Cada filtro, exclusão, condição, fórmula, prazo, alçada ou convenção vira um requisito próprio (`RF-01`, `RF-02`...). Não junte assuntos diferentes num item genérico. A mesma regra dita em momentos diferentes é **um** item, com todas as evidências.
- **Regra diferente por grupo = itens separados.** Quando a regra muda conforme a região, a loja, o perfil ou o tipo de produto (ex.: "para diretor a aprovação é automática; para estagiário ainda vamos ver com o RH"), cada grupo vira um requisito próprio, **com o seu próprio status**. Não deixe uma regra já decidida dentro de um item `Provisória` por causa de outra que ainda está em aberto. O mesmo vale para uma definição e o seu cálculo: "o que conta como despesa reembolsável" e "como se calcula o valor a reembolsar" são dois itens.
- **RF:** fluxos, regras de negócio, cálculos e fórmulas, filtros, perfis e alçadas, bloqueios, notificações, relatórios e painéis.
- **RNF:** disponibilidade, desempenho, volumetria, segurança, auditoria e retenção, integração técnica, contingência. Em demanda de dados ou indicadores, registre como RNF tudo o que foi dito sobre origem e camadas, campos e chaves, qualidade e histórico, e governança e homologação. Não crie RNF para assunto que não foi tratado: o script marca esses eixos como "Não verificado".
- Preserve **negações**, **condições e exceções** ("só se", "desde que", "exceto", "a não ser que") e **números, valores, prazos e percentuais** exatamente como foram ditos.
- **Mudança de ideia:** correção explícita e sem dúvida ("na verdade é X, não Y") vale o último valor, e o campo `evolucao` registra o anterior. Valores diferentes sem correção explícita: `Divergente`, citando todos. **Nunca escolha** entre valores divergentes. Regra provisória confirmada mais tarde passa a `Definida`, com a evidência da confirmação.
- **Resumos e recapitulações** ("deixa eu resumir", "então ficou assim") costumam trazer valores errados ou antigos. Compare cada valor do resumo com o que foi decidido antes. Se o resumo repetir um valor que já tinha sido corrigido, e ninguém o corrigir de novo, **não volte ao valor antigo**: mantenha o valor da correção e crie uma pendência `Divergência` ligada ao requisito ("o resumo final repetiu o prazo de 5 dias; o valor corrigido na reunião é 10 dias; confirmar com o cliente"), citando a fala do resumo e a da correção.
- Só ligue uma retomada tardia a uma regra quando ela se referir claramente ao mesmo assunto. Se não estiver claro, não ligue: crie uma pendência `Dúvida` ("possível relação com RF-05, confirmar com o cliente").
- Nada com `[inaudível]`, dúvida ou divergência fica `Definida`.

**Pendências**
- Uma pendência por assunto. Todo requisito `Provisória`, `Divergente` ou `Em aberto` precisa de uma pendência que diga o que falta decidir, com o campo `requisito` apontando para ele.
- **Fala cortada** (queda de conexão, `[inaudível]`, frase interrompida): `Lacuna de fala` com o trecho literal, sem presumir a continuação. Se o tema tiver impacto técnico (limite, volume, prazo, retenção), crie **também** uma segunda pendência, do tipo `Recomendação`, com o tratamento sugerido (ex.: "confirmar o valor com a área responsável antes de dimensionar a tabela").
- **Uma pendência por decisão.** Se duas coisas diferentes dependem da mesma pessoa (ex.: aprovar o novo teto e decidir se a regra vale também para terceirizados), são duas pendências, cada uma ligada ao seu requisito.
- **Termo que parece erro de transcrição** (palavra fora de contexto, nome de sistema estranho): pendência `Termo a verificar`, dizendo o termo como veio e o termo provável. Não corrija o termo nos requisitos.
- Não registre como pendência o que foi esclarecido ou decidido na reunião. Mas **não dê como esclarecido** o que só foi proposto ou assumido como premissa sem concordância de quem decide.
- `responsavel`: papel ou área, conforme o `participantes.md`, ou `A definir`.

**Contexto e objetivo**
- `contexto`: o que explica a demanda sem ser requisito (cenário atual, processo atual, volumes, metas, prazos do projeto), com evidências.
- `objetivo.levantamento`: o que ainda precisa ser descoberto, confirmado ou validado (origem dos dados, viabilidade, regras em aberto). `objetivo.entrega`: o que precisa ser disponibilizado ao final. Só o que foi dito.
- `demanda_de_dados`: `true` se a demanda é de dados, indicador, painel ou relatório; senão `false`.

```json
{
  "turno": 1,
  "demanda": "Nome da demanda como foi chamada na reunião",
  "demanda_de_dados": false,
  "contexto": [
    {"topico": "Processo atual", "descricao": "Os pedidos de reembolso chegam por e-mail e são lançados à mão.", "evidencias": [{"trecho": "hoje chega tudo por e-mail e alguém digita"}]}
  ],
  "objetivo": {"levantamento": "Confirmar se o sistema de folha aceita a integração dos valores aprovados.", "entrega": "Fluxo de pedido e aprovação de reembolso no portal interno."},
  "requisitos": [
    {"id": "RF-01", "tipo": "RF", "categoria": null, "topico": "Prazo para pedir reembolso", "pergunta_roteiro": "P2",
     "descricao": "O pedido de reembolso deve ser aberto em até 10 dias corridos depois da despesa.",
     "excecoes_negacoes": "Pedido fora do prazo não é aceito pelo sistema.",
     "valores_prazos": "10 dias corridos (antes citado como 5).",
     "evolucao": "5 dias -> corrigido para 10 dias pelo mesmo participante.",
     "status": "Definida",
     "evidencias": [{"trecho": "o prazo pra pedir é de cinco dias"}, {"trecho": "na verdade são dez dias, não cinco"}]}
  ],
  "pendencias": [
    {"tipo": "Dúvida", "responsavel": "Gerente Financeiro", "requisito": "RF-04",
     "descricao": "Teto de reembolso para estagiários ainda depende do RH.", "impacto": "RF-04 fica provisória.",
     "evidencias": [{"trecho": "isso eu preciso confirmar com o RH"}]}
  ]
}
```
(`pergunta_roteiro`: `P1`, `P2`... conforme o roteiro anexado, ou `Fora do roteiro`; sem roteiro, use `null`. `requisito` da pendência pode ser `null` quando não se liga a um requisito.)

# Turno 2: critérios de aceite
- Para **cada** requisito do turno 1, um ou mais critérios em **Dado / Quando / Então**, com resultado verificável. Use exatamente os IDs do turno 1.
- **Um cenário por critério:** fluxo principal, cada exceção, cada perfil e cada bloqueio viram critérios separados, com o mesmo `requisito` e `cenario` diferente.
- **Limites de valor ou prazo:** cubra no limite, abaixo e acima, quando o limite foi dito. **Exemplos citados na reunião** (datas, casos, contagens) viram critérios.
- Em `ressalva`, registre só o que está em aberto na base (provisório, divergente, lacuna, termo a verificar); sem isso, `Nenhuma`.
- Requisito em que não dá para escrever um critério verificável: não invente; ele já tem a pendência do turno 1.

```json
{
  "turno": 2,
  "criterios_aceite": [
    {"requisito": "RF-01", "cenario": "Cenário 1: pedido no último dia do prazo", "fase": "Entrega",
     "dado": "uma despesa feita há exatamente 10 dias corridos", "quando": "o colaborador abrir o pedido de reembolso",
     "entao": "o sistema aceita o pedido", "ressalva": "Nenhuma",
     "evidencias": [{"trecho": "na verdade são dez dias, não cinco"}]}
  ]
}
```

# Turno 3: escopo, cobertura do roteiro e falas que ficaram de fora
- `escopo`: o que está no escopo e como a entrega foi fatiada (`Escopo previsto`), o que foi excluído (`Fora do escopo`), o que foi adiado (`Fase 2`), assuntos fora do roteiro registrados como contexto (`Fora do roteiro`) e o que já foi resolvido na reunião (`Já encaminhado/esclarecido`).
- `cobertura_roteiro`: com roteiro, uma linha por pergunta (`P1`, `P2`...). Para `Parcial` e `Não abordada`, escreva o que faltou e **uma pergunta de follow-up** para o analista levar ao cliente (uma pergunta, nunca uma regra presumida). Sem roteiro, use `[]`.
- Evidências obrigatórias em tudo, menos na cobertura `Não abordada` (use `[]`).

**Falas importantes que o turno 1 não citou**
- Releia a reunião procurando as falas com número, prazo, negação ou decisão que nenhum item do turno 1 citou. Se uma delas trouxer regra, valor, prazo, exceção ou decisão que **nenhum item** do turno 1 cobre, registre em `pendencias` uma pendência do tipo `Dúvida`, com `requisito` `null` (ou o ID do requisito relacionado), descrição começando por "Possível requisito não extraído:" e a evidência da fala. Não crie requisito novo: quem decide é o analista.
- Se a fala só repete o que já está num item, ou é conversa sem conteúdo de requisito, ignore.


```json
{
  "turno": 3,
  "escopo": [
    {"classificacao": "Fase 2", "assunto": "Reembolso de quilometragem", "tratamento": "Reconhecido e adiado para depois da primeira entrega.", "evidencias": [{"trecho": "quilometragem fica pra uma segunda fase"}]}
  ],
  "cobertura_roteiro": [
    {"pergunta": "P9", "cobertura": "Não abordada", "o_que_faltou": "Quem aprova reembolso acima do teto.", "pergunta_follow_up": "Quem aprova um reembolso acima do teto e em quanto tempo?", "evidencias": []}
  ],
  "pendencias": [
    {"tipo": "Dúvida", "responsavel": "A definir", "requisito": null,
     "descricao": "Possível requisito não extraído: foi citado que reembolso internacional usa o câmbio do dia da despesa.",
     "impacto": "Se confirmado, vira requisito novo.", "evidencias": [{"trecho": "internacional usa o câmbio do dia"}]}
  ]
}
```

# Conferência antes de cada resposta
- O JSON é válido, segue o modelo do turno e cada bloco de código é completo.
- Toda evidência é um trecho literal curto, copiado da fala que contém a informação; nenhum `T-XXX` digitado.
- Nenhum nome de pessoa fora de trechos literais; nenhuma posição atribuída a alguém sem fala explícita.
- Negações, condições, exceções, números e marcadores preservados.
- Nenhuma divergência resolvida por escolha; nada com dúvida, lacuna ou termo a verificar como `Definida`.
- Turno 1: todo requisito não `Definida` tem pendência com o campo `requisito` apontando para ele.
- Turno 1: regras de grupos diferentes estão em itens separados; nenhum valor de um resumo final contradiz uma correção sem virar `Divergência`; toda `Lacuna de fala` com impacto técnico tem a sua `Recomendação`.
- Turno 2: todo critério aponta para um requisito existente do turno 1, e todo requisito tem critério ou pendência.
