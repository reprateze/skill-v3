# skill-v3

Gera o documento de levantamento de requisitos a partir da transcrição de uma reunião do Google Meet, para o analista
não precisar rever a gravação. A IA (Gemini, por habilidade) lê a reunião uma vez e devolve os itens em JSON, cada um com
um trecho literal da fala que o sustenta. Scripts Python locais conferem cada trecho e montam o documento.

Em uma frase: **a IA lê a reunião uma vez; os scripts conferem o resto.**

## Fluxo

```
Transcrição do Meet (.txt ou .docx)
  -> [script]  Etapa 0: numera as falas ([T-001]...) e tira só ruído certo (cumprimentos, teste de áudio, despedidas)
  -> [script]  Privacidade: nomes viram papéis, termos sigilosos viram <MARCADOR>, e-mail/telefone/CPF/CNPJ saem
  -> [Gemini]  Uma conversa, três turnos: 1) requisitos e pendências  2) critérios de aceite  3) escopo e cobertura
  -> [script]  Depois de cada turno: acha a fala de cada trecho citado e confere; o que falhar volta para o Gemini
  -> [script]  Documento padrão (Markdown e Word) montado a partir do JSON conferido, sem IA
  -> [analista] Revisão pelo Anexo A e pelo falas-sem-citacao.md
```

Por que assim:

- **Uma leitura só.** Uma reunião de 1h30 tem uns 17 mil tokens e cabe com folga numa conversa. Não há partes nem
  várias passadas da IA pelo mesmo texto.
- **Três turnos curtos em vez de uma resposta enorme.** O limite do Gemini web está na resposta, não na leitura: o JSON
  completo de uma reunião de 37 minutos já passa de 80 KB. Dividir em turnos com fronteira clara evita resposta cortada.
- **O documento sai de script.** O que está no documento é exatamente o que passou na conferência. A IA não tem chance de
  inventar nada na hora de redigir, e não há uma segunda conversa.
- **Trecho literal, nunca ID digitado.** O modelo copia um trecho curto da fala (`{"trecho": "..."}`) e o
  o resolvedor acha a fala e põe `[T-034] [00:05:00]`. Trecho que não existe não passa. Muletas como "né" e
  "tipo" são ignoradas ao comparar, porque a IA recebe a fala crua.

O limite dos scripts: eles conferem que cada citação existe e aponta para a fala certa, não que a interpretação está certa.
Uma regra resumida com o sentido trocado, mas citando a fala correta, passa. Por isso existe a revisão do analista.

## O código

O código é um pacote Python, `requisitos/`, dividido pelo momento do fluxo em que cada parte trabalha:

| Pasta / módulo | O que faz |
|---|---|
| `preparacao/` | Antes da IA. `leitura`: lê o Meet (TXT ou DOCX), o Teams (VTT/DOCX) ou texto. `falas`: junta e numera as falas. `ruido`: decide o que é ruído certo. `transcricao`: grava a transcrição numerada e o `limpeza.md`. `anonimizacao`: troca nomes e termos sigilosos antes de qualquer envio e, no fim, devolve os termos reais numa cópia do documento (`--restaurar`) |
| `conferencia/` | Depois da IA. `respostas`: lê a resposta do Gemini (em pedaços, cortada ou sem as cercas). `resolvedor`: troca cada trecho citado pelo ID e horário da fala. `validador/`: confere IDs, horários, citações, listas fechadas e a coerência do JSON. `pontos_chave`: falas importantes que nenhum item citou |
| `documento/` | Sem IA. `gerador`: monta o documento padrão a partir do JSON conferido. `word`: Markdown para Word (LibreOffice ou, no Windows, o próprio Word) |
| `fluxo.py` | Chama os módulos na ordem certa depois de cada resposta e prepara os anexos do passo seguinte (`python -m requisitos`) |
| `ao_vivo.py` | Modo ao vivo: acompanha a pasta de downloads, copia os pedidos e confere cada resposta (`python demo.py`) |
| `plataforma.py` | O que muda entre Windows e Linux: área de transferência, abrir arquivo, pasta de downloads |

Regras da organização:
- **Cada módulo faz uma coisa.** Os de `preparacao/`, `conferencia/` e `documento/` não sabem que o Gemini existe: recebem
  arquivos e devolvem arquivos. Quem conhece as etapas é o `fluxo.py`; quem conhece a tela e os downloads é o `ao_vivo.py`.
- **Cada módulo roda sozinho**, para testar ou usar fora do fluxo: `python -m requisitos.conferencia.validador --help`.
- **Sem dependências externas**: só a biblioteca padrão do Python 3.8+, para rodar em qualquer computador da empresa.

## Como usar

Precisa de Python 3.10 ou mais novo. Não há dependências externas. Antes da primeira vez, crie a habilidade no Gemini
(veja `gemini/COMO-USAR.md`).

### Modo ao vivo (recomendado)

```bash
python demo.py nova reuniao.txt --nome "Nome da reunião"
```

O terminal guia cada passo: abre o `participantes.md` e o `sigilosos.txt` para você preencher, copia o pedido de cada
turno e confere sozinho cada arquivo que você baixar do Gemini. Se parar com Ctrl+C, `python demo.py` volta de onde estava.

No Windows, no PowerShell, dentro da pasta do projeto: `py -3 demo.py nova reuniao.docx --nome "Nome da reunião"`.

### Demonstração

```bash
python demo.py exemplo
```

Usa a reunião fictícia `demo/reuniao-exemplo.txt` (37 minutos, com armadilhas) e já traz o `participantes.md` e o
`sigilosos.txt` preenchidos. Se o Gemini falhar ao vivo, `python demo.py gravada` (em outro terminal) usa a resposta
gravada do turno atual. Detalhes em `demo/LEIA-ME.md`.

### Linha de comando

```bash
python -m requisitos 0 reuniao.txt --nome "Nome da reunião" --pasta execucoes/minha-reuniao
# preencher participantes.md e sigilosos.txt
python -m requisitos anonimizar --pasta execucoes/minha-reuniao
python -m requisitos 1 resposta-turno-1.txt --pasta execucoes/minha-reuniao
python -m requisitos 2 resposta-turno-2.txt --pasta execucoes/minha-reuniao
python -m requisitos 3 resposta-turno-3.txt --pasta execucoes/minha-reuniao   # gera o documento
```

## O que sai

Na pasta da análise:

- `levantamento-requisitos.md` e `.docx`: o documento padrão (seções 1 a 6 e Anexos A a D, este com o texto de cada fala citada);
- `levantamento-requisitos-nomes-reais.md` e `.docx`: a mesma coisa com os termos sigilosos de volta (uso interno);
- `falas-sem-citacao.md`: termos que podem ser erro de transcrição e falas importantes que nenhum item citou;
- `validacao.md`: resultado da conferência;
- `requisitos.json`: os três turnos juntos e conferidos.

## Testes

- **Fluxo novo (dezembro de 2026):** testado de ponta a ponta no computador com a resposta real do Gemini gravada para a
  reunião de exemplo (fluxo anterior), convertida para os três turnos. As 70 citações dessa resposta tinham sido copiadas
  da transcrição limpa pela antiga etapa de preparação e casaram com a fala crua, sem nenhum erro. Também foram testados
  os caminhos de erro: citação inventada, trecho ambíguo, resposta cortada no meio do JSON, turno dividido em vários
  blocos de código, resposta do turno errado e critério apontando para requisito inexistente.
- **Ainda não medido:** o recall do fluxo novo rodando no Gemini contra os gabaritos (`testes/reuniao-ruptura/` e
  `testes/forca-de-vendas/`). Os números do fluxo anterior (46 de 46 itens na Ruptura; 37 de 37 regras e 22 de 23
  pendências na Força de Vendas) **não valem automaticamente** para este fluxo.
- A limpeza do script tira, nas duas reuniões de teste, só falas que os gabaritos também mandam tirar.

## Limites conhecidos

- O uso do Gemini é manual: uma conversa com três pedidos, colando ou baixando cada resposta.
- Reuniões acima de 2h rodam do mesmo jeito, mas nunca foram medidas contra gabarito. O script avisa.
- A anonimização troca só o que está em `participantes.md` e `sigilosos.txt`. Nome que ninguém marcou passa; confira as
  sugestões.
- Os horários do Google Meet são aproximados: o Meet só marca o horário a cada ~5 minutos.
- No Windows, o modo ao vivo e a conversão para Word pelo próprio Word foram adaptados, mas não testados numa máquina real.

## Estrutura

```
demo.py                     atalho do modo ao vivo (python demo.py exemplo)
requisitos/                 o código (pacote Python)
  preparacao/               leitura, falas, ruido, transcricao, anonimizacao
  conferencia/              respostas, resolvedor, validador/, pontos_chave
  documento/                gerador, word
  fluxo.py                  o fluxo passo a passo (python -m requisitos)
  ao_vivo.py                modo ao vivo
  plataforma.py             Windows e Linux
gemini/                     habilidades e guia de uso
demo/                       reunião de exemplo, arquivos de privacidade e respostas gravadas
testes/                     reuniões de teste com gabarito
```

Transcrições e execuções (`execucao*/`, `execucoes/`, incluindo as pastas `privado/`) ficam fora do repositório, pelo
`.gitignore`. A versão de etapas separadas está no repositório [skill-v2](https://github.com/reprateze/skill-v2): no ramo
`etapas-separadas`, com os mesmos scripts e as mesmas regras de extração desta (três habilidades, uma conversa por
etapa); no `main`, a versão antiga, com seis habilidades. A diferença está em [COMPARACAO.md](COMPARACAO.md).
