# Demonstração

- `reuniao-exemplo.txt`: reunião fictícia no formato do Google Meet (Painel de Ruptura de Estoque, 37 minutos, 7
  pessoas, duas dividindo o microfone da sala). Tem armadilhas plantadas: uma correção feita 20 minutos depois, uma decisão
  sem consenso e uma fala cortada por queda de conexão. O gabarito está em `testes/reuniao-ruptura/GABARITO.md`.
- `participantes.md` e `sigilosos.txt`: a privacidade já preenchida para essa reunião.
- `gravadas/turno-1.txt` a `turno-3.txt`: plano B. É a resposta **real** do Gemini para essa reunião, gravada no fluxo
  anterior (dezembro de 2026) e convertida para os três turnos do fluxo atual. As evidências estão como trechos
  literais, então o resolvedor trabalha de verdade quando elas são usadas. Foram mantidas as fases [Levantamento] e
  [Entrega] que o Gemini deu a cada critério; a ligação entre pendência e requisito foi feita por script (mesma fala
  como evidência), porque o fluxo anterior não pedia isso.

## Roteiro sugerido

1. Limpe a pasta Downloads e confira que a habilidade `requisitos-extracao` está criada no Gemini.
2. `python demo.py exemplo`: mostre a `limpeza.md` (o que o script tirou e por quê) e o `participantes.md`; aperte Enter.
   Mostre a `transcricao.md` que vai para o Gemini, já sem nomes.
3. Turno 1 ao vivo no Gemini. Se algo der errado (demora, resposta cortada, habilidade não ativou), em outro terminal:
   `python demo.py gravada`. O terminal principal percebe e segue.
4. Turnos 2 e 3 do mesmo jeito.
5. O Word abre sozinho. Mostre o Anexo A, o `falas-sem-citacao.md` e uma referência `[T-XXX]` levando à fala na transcrição.

Para recomeçar do zero, rode `python demo.py exemplo` de novo: a análise de exemplo é apagada e refeita.
