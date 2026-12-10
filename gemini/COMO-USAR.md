# Como usar com o Gemini

O fluxo usa uma habilidade só: `requisitos-extracao`. Os scripts rodam no seu computador, entre um turno e outro.

## 1. Criar a habilidade (uma vez)

No Gemini: Habilidades, Criar, Enviar, e escolha a pasta `gemini/habilidades/requisitos-extracao/`.

- Se você já tinha as cinco habilidades do fluxo anterior (`requisitos-1-preparacao` até `requisitos-4-documento`),
  apague-as ou desative-as, para o Gemini não escolher uma delas por engano.
- Use o modelo mais forte disponível (Pro, com raciocínio). O modelo rápido tende a resumir e "consertar" fala.
- Mudou o `SKILL.md`? Envie a pasta de novo.

## 2. Rodar uma reunião

O jeito mais simples é o modo ao vivo (`python demo.py nova reuniao.txt --nome "..."`): ele copia cada pedido e confere
cada arquivo baixado. Na mão, os passos são estes:

| Passo | Onde | O que fazer |
|---|---|---|
| 0 | terminal | `python gemini/passo.py 0 reuniao.txt --nome "Nome da reunião"` (se tiver roteiro, salve como `execucao-gemini/roteiro.md` antes) |
| Privacidade | você | Preencha `participantes.md` (papel de cada pessoa) e `sigilosos.txt`; depois `python gemini/passo.py anonimizar` |
| Turno 1 | Gemini, conversa nova | Anexe os arquivos de `enviar/` e peça: `@requisitos-extracao Extraia os requisitos desta reunião. Turno 1: contexto, objetivo, requisitos e pendências.` Depois: `python gemini/passo.py 1 resposta.txt` |
| Turno 2 | mesma conversa | `Turno 2: agora os critérios de aceite de todos os requisitos do turno 1.` Depois: `python gemini/passo.py 2 resposta.txt` |
| Turno 3 | mesma conversa | `Turno 3: agora o escopo e a cobertura do roteiro.` Depois: `python gemini/passo.py 3 resposta.txt` (gera o documento) |

Dicas que vieram dos testes:

- Chame a habilidade com `@requisitos-extracao` no primeiro pedido. Sem o `@`, o Gemini pode não ativá-la.
- Cole o pedido com Ctrl+V em vez de digitar: um pedido diferente pode confundir o modelo sobre qual turno é.
- Antes de uma demonstração, limpe a pasta Downloads.

## Quando der erro

O `passo.py` grava `correcao.txt` e já copia o texto. Cole na **mesma conversa**, pegue a nova resposta e rode o mesmo
comando de novo. Esse ciclo é normal: é a conferência fazendo o papel de trava.

## Resposta longa

A habilidade pede que o Gemini divida uma resposta longa em vários blocos de código, cada um um JSON completo. O script junta
sozinho. Se ainda assim ele escrever `CONTINUA`, diga "continue" e passe todos os pedaços:
`python gemini/passo.py 1 r1.txt r2.txt`.

`python gemini/passo.py status` mostra em que passo você está.
