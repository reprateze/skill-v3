#!/usr/bin/env python3
"""
Gera a reunião de teste "Painel de Ruptura de Estoque" no formato de transcrição do Google Meet.
Empresa, pessoas e sistemas são fictícios. As armadilhas estão marcadas com # ARMADILHA
e descritas no GABARITO.md (NÃO enviar o gabarito ao Gemini).

Uso: python gerar_reuniao.py   -> grava reuniao-ruptura.txt nesta pasta
"""
from pathlib import Path

L, F, M, S, P, D = ("Lucas Andrade", "Fernanda Lima", "Marcos Vieira", "Sala de Reunião 3",
                    "Paula Siqueira", "Diego Martins")

FALAS = [
    # ---------------- abertura e logística (ruído)
    (L, "Bom dia, pessoal. Tão me ouvindo?"),
    (F, "Bom dia, Lucas. Ouvindo sim."),
    (M, "Bom dia. Lucas, tá cortando um pouco o seu áudio."),
    (L, "Hum, peraí, vou desligar a câmera. E agora?"),
    (M, "Agora tá bom."),
    (S, "Bom dia, aqui é o Sérgio, gerente regional Norte, tô aqui na sala três com a Tatiane, da regional Sul."),
    (S, "Oi, bom dia, Tatiane falando."),
    (L, "Ótimo, bom dia a vocês. A Paula, da engenharia de dados, entra daqui a pouco, e o Diego, do BI, entra mais pro fim. "
        "Só avisando que a reunião tá sendo gravada e transcrita, pra eu montar o documento de requisitos. Tudo bem pra todo mundo?"),
    (F, "Tudo bem."),
    (M, "Pode gravar."),
    (S, "Sem problema. Aqui é o Sérgio, tudo bem pra nós dois."),
    # ---------------- contexto
    (L, "Então, eu sou o Lucas, analista de requisitos. O objetivo hoje é entender o indicador de ruptura de estoque nas lojas, "
        "as regras de cálculo, de onde vêm os dados e o que vocês querem ver no painel. Fernanda, você começa pelo contexto?"),
    (F, "Começo. Eu sou a Fernanda, gerente de supply chain da Farmácias Vida Nova. A gente tem cento e vinte lojas, "
        "divididas em duas regionais, a Norte e a Sul. Hoje a ruptura é medida numa planilha que o Marcos monta toda segunda-feira, "
        "e ela tá em torno de quatro e meio por cento, o que é alto pro setor."),
    (M, "E é uma planilha bem pesada, viu. Eu tiro o relatório de estoque do Nexus, que é o nosso ERP, cruzo com o cadastro "
        "de produtos e com as vendas. Levo quase um dia inteiro."),
    (L, "Nexus é o ERP de vocês, certo? E o objetivo do projeto, Fernanda?"),
    (F, "Tirar isso da planilha. Calcular no Data Lake, todo dia, e mostrar no Interact, por loja, por região, por categoria "
        "e por curva ABC. E eu quero ver a lista dos produtos em ruptura, pra cobrar a reposição."),
    (L, "Então: cálculo diário no Data Lake, painel no Interact e lista de produtos em ruptura. Isso?"),
    (F, "Isso."),
    # ---------------- definição
    (L, "Vamos pra regra. O que é ruptura pra vocês?"),
    (M, "Ruptura é quando o produto tá no mix da loja e o estoque disponível tá zerado. Zero ou negativo, que às vezes o sistema "
        "deixa negativo por erro de baixa."),
    (L, "Estoque disponível é o estoque físico?"),
    (M, "Não. É o físico menos o que tá reservado pro e-commerce, a retirada na loja. Se tem duas unidades e as duas tão "
        "reservadas pra retirada, pro cliente do balcão é ruptura."),  # ARMADILHA negação + definição
    (L, "Físico menos reservado. E o que é estar no mix da loja?"),
    (M, "SKU ativo no cadastro e que teve pelo menos uma venda naquela loja nos últimos 90 dias."),  # ARMADILHA valor que muda depois
    (L, "Ativo no cadastro e com venda nos últimos 90 dias, por loja. E o cálculo é por SKU e loja?"),
    (M, "Isso. A unidade é o par SKU e loja. A taxa é o número de pares em ruptura dividido pelo número de pares no mix, "
        "vezes cem."),
    (L, "E em que momento do dia vocês olham o estoque?"),
    (F, "A foto do estoque é tirada às 8 da manhã, depois que o inventário noturno termina."),  # ARMADILHA resumo errado depois
    # ---------------- exclusões
    (L, "Tem produto que fica fora do cálculo?"),
    (F, "Tem. Produto fora de linha, que tá com status descontinuado no cadastro, sai. E sazonal fora de época sai também, "
        "tipo protetor solar no inverno, repelente fora do verão."),
    (L, "Como eu sei o que é sazonal e qual a época?"),
    (M, "Não tem isso no cadastro. Eu tenho uma lista na minha planilha, com o produto e os meses de venda. Posso mandar."),
    (L, "Então a lista de sazonais vem de você, e depois a gente vê como manter. E produto em promoção?"),
    (F, "Produto em promoção não sai do cálculo. Ruptura em promoção é a pior que tem, o cliente vem pelo encarte e não acha."),
    (L, "Promoção não sai. E medicamento controlado?"),
    (F, "Controlado fica fora. A reposição dele depende de receita, de livro de registro, não é falha de abastecimento."),
    (M, "Aí eu discordo, Fernanda. Controlado zerado é ruptura sim, o cliente sai sem o remédio. Pra mim tem que entrar."),
    (F, "Hum. Deixa a gente ver isso depois, não vamos travar aqui."),  # ARMADILHA divergência sem solução
    (L, "Tá, vou deixar os controlados como ponto em aberto."),
    # ---------------- regra regional
    (S, "Lucas, aqui é o Sérgio. Uma coisa importante pro Norte: lá o caminhão do CD vai uma vez por semana. Zerou na segunda, "
        "só repõe na sexta. Se contar todo dia, o Norte fica sempre vermelho."),
    (F, "A gente discutiu isso com a diretoria. Pra regional Norte, só conta ruptura se o SKU ficar zerado dois dias seguidos. "
        "Eu acho que foi aprovado, mas preciso confirmar com o diretor de operações."),  # ARMADILHA regra por região, provisória
    (S, "Tatiane falando. No Sul a entrega é diária, então conta normal, todo dia."),
    (L, "Então: no Norte, ruptura só se ficar zerado dois dias seguidos, a confirmar com a diretoria. No Sul, conta todo dia."),
    (F, "Isso."),
    # ---------------- meta e curva ABC
    (L, "E meta, vocês têm?"),
    (F, "Meta geral é abaixo de 3%. Pra curva A, abaixo de 2%."),
    (L, "E como vocês calculam a curva ABC?"),
    (M, "Pelo faturamento da loja nos últimos três meses. A é o que soma 80% do faturamento, B os próximos 15% e C o resto. "
        "Eu recalculo todo mês."),
    (L, "Curva por loja, então? Um produto pode ser A numa loja e C em outra?"),
    (M, "Pode. É por loja."),
    (S, "Sérgio aqui. No Norte o perfil é bem diferente, então faz sentido ser por loja."),
    ("PAUSA", 240),  # esperando a Paula entrar
    # ---------------- engenharia de dados
    (P, "Oi, gente, desculpa, tava em outra reunião. Paula, engenharia de dados."),
    (L, "Oi, Paula! A reunião tá sendo gravada, tudo bem? Resumindo: ruptura é SKU no mix da loja com estoque disponível zerado "
        "ou negativo, foto às 8, e queremos calcular no lake. O que já existe?"),
    (P, "Tudo bem gravar. Então, no lake a gente tem na bronze a tabela de estoque do nexo, a de cadastro de produto e a de vendas "
        "por loja. A de estoque é a posição diária, por loja e SKU."),  # ARMADILHA termo transcrito errado (nexo = Nexus)
    (L, "E ela tem o estoque reservado pro e-commerce?"),
    (P, "Isso eu não sei. O físico vem com certeza. O reservado talvez esteja em outra tabela, de pedidos do e-commerce. "
        "Eu teria que olhar."),
    (L, "Fica como pendência técnica. E desde quando tem estoque no lake?"),
    (P, "A ingestão de estoque começou em março de 2026. Antes disso não tem."),
    (F, "Mas eu quero ver 12 meses no painel."),
    (P, "Aí precisa de uma carga histórica do Nexus, que é um item separado, com prazo próprio. Não sei se o Nexus guarda "
        "a posição diária antiga, talvez só a mensal."),
    (L, "Então a carga histórica é uma dependência, e existe o risco de só ter posição mensal antes de março. E quanto tempo "
        "o dado fica guardado?"),
    (P, "A bronze de estoque fica [inaudível] dias, depois vai pro armazenamento frio. Na silver e na gold são três anos."),  # ARMADILHA lacuna
    (L, "Silver e gold três anos. E a carga é diária?"),
    (P, "Diária. O Nexus fecha o inventário noturno às 7, a gente puxa às 7 e meia e a gold fica pronta até as 9."),
    (L, "Perfeito, bate com a foto das 8."),
    # ---------------- ruído fora do assunto
    (S, "Sérgio aqui, desculpa a interrupção, alguém viu o jogo ontem? Que vergonha aquele segundo tempo."),
    (M, "Nem me fala, desliguei a TV no intervalo."),
    (S, "Pois é. Bom, voltando."),
    # ---------------- gold e qualidade
    ("PAUSA", 150),  # Paula compartilhando a tela com o modelo do lake
    (L, "Paula, como você imagina a gold?"),
    (P, "Uma tabela detalhada, uma linha por SKU, loja e dia, com a flag de mix, a flag de ruptura e o motivo de exclusão, "
        "e uma visão agregada por dia, loja, região, categoria e curva."),
    (L, "E a curva ABC, vocês calculam no lake?"),
    (P, "Dá pra calcular, a gente tem a venda. Mas aí a regra tem que ser exatamente a do Marcos."),
    (M, "Faturamento dos últimos três meses, por loja, 80, 15 e 5. Eu mando a planilha pra conferir."),
    (L, "E erro de cadastro, tipo produto sem categoria?"),
    (P, "Tem bastante produto sem categoria. Eu sugiro jogar numa categoria Sem categoria, em vez de tirar."),
    (F, "Concordo, não tira. Mostra como Sem categoria que aí eu cobro o cadastro."),
    # ---------------- gancho: correção do mix
    (M, "Lucas, voltando naquele ponto do mix. Na verdade é 60 dias, não 90. Noventa era a regra antiga, mudou no ano passado."),  # ARMADILHA correção tardia
    (F, "Isso, 60. Eu tinha esquecido também."),
    (L, "Corrigindo então: no mix, SKU ativo com venda na loja nos últimos 60 dias."),
    (S, "Tatiane falando. Uma coisa que não é bem do indicador: no Sul a gente tem muito problema de produto vencido na "
        "prateleira. Ele conta como estoque, mas não dá pra vender."),
    (F, "Isso é outro assunto, Tatiane, mas é bom registrar."),  # ARMADILHA fora do roteiro
    ("PAUSA", 200),  # esperando o Diego
    # ---------------- BI
    (D, "Bom dia, pessoal, cheguei. Diego, do BI."),
    (L, "Oi, Diego. Tá sendo gravada, tudo bem? A gente precisa do painel no Interact lendo da gold, atualizado todo dia."),
    (D, "Tudo bem. O Interact lê da gold pelo conector. Eu agendo a atualização às 9 e meia, depois da gold."),
    (L, "E os filtros?"),
    (F, "Loja, regional, categoria, curva ABC e fornecedor."),
    (L, "E quem vê o quê?"),
    (F, "Gerente de loja vê só a loja dele. Gerente regional vê a regional. Supply e diretoria veem tudo."),
    (D, "Isso eu faço com segurança por linha. Preciso da lista de qual usuário é gerente de qual loja."),
    (F, "Eu te mando essa lista."),
    (M, "Ah, e seria bom o gerente da loja receber um e-mail quando um produto curva A zerar."),  # ARMADILHA dito uma vez, de passagem
    (F, "Isso, isso é importante."),
    (L, "Tá. Diego, e o volume? São 120 lojas vezes uns 8 mil SKUs por dia."),
    (D, "Dá quase um milhão de linhas por dia na detalhada. O conector do Interact tem um limite de linhas por consulta, "
        "acho que é de"),  # ARMADILHA fala cortada
    (L, "Diego? Acho que caiu."),
    (M, "Caiu, a bolinha dele ficou cinza."),
    (L, "Tá, depois eu confirmo com ele esse limite."),
    # ---------------- fase 2 e fora do escopo
    (F, "Lucas, eu queria ver também quanto a gente perde de venda com a ruptura. Média de venda dos últimos 28 dias vezes "
        "os dias em ruptura."),
    (L, "Isso entra agora?"),
    (F, "Não, deixa pra segunda fase. Primeiro o indicador certo."),  # ARMADILHA fase 2
    (L, "Venda perdida na fase dois. E ruptura no CD e no e-commerce?"),
    (F, "Não entra. O CD tem indicador próprio, e o e-commerce é outro time. Previsão de demanda também não é desse projeto."),  # ARMADILHA fora do escopo
    (S, "Tatiane aqui. Voltando lá na regra do Norte: no Sul tem duas lojas que também recebem só uma vez por semana, "
        "Pelotas e Rio Grande. Elas deviam ter a mesma regra dos dois dias?"),  # ARMADILHA complemento tardio
    (F, "Boa, Tatiane. Eu acho que sim, mas aí a regra vira por loja, não por regional. Vou levar isso junto pra diretoria."),
    (L, "Anotado: a regra dos dois dias pode passar a ser por loja, com Pelotas e Rio Grande, a confirmar com a diretoria."),
    (D, "Voltei, desculpa, caiu a internet aqui."),
    (L, "Sem problema, Diego. Depois te pergunto daquele limite."),
    (F, "E prazo: eu queria o painel até o fim de fevereiro de 2027. Em março tem a convenção de gerentes."),
    (P, "Sem a carga histórica dá. Com os 12 meses, depende do Nexus."),
    # ---------------- resumo com erros
    (L, "Deixa eu resumir. Ruptura é o par SKU e loja no mix com estoque disponível zerado ou negativo, físico menos reservado, "
        "na foto das 6 da manhã."),  # ARMADILHA resumo errado, corrigido
    (F, "Às 8, Lucas, não às 6. O inventário noturno só termina às 7."),
    (L, "Às 8, corrigido. Mix é SKU ativo com venda nos últimos 90 dias na loja. Saem fora de linha e sazonal fora de época. "
        "Promoção fica. Controlado em aberto. Norte só conta com dois dias zerado, a confirmar."),  # ARMADILHA resumo repete 90, ninguém corrige
    (M, "Isso."),
    (L, "Meta 3% geral e 2% na curva A, curva por loja. Painel com filtros por loja, regional, categoria, curva e fornecedor, "
        "acesso por perfil. Venda perdida na fase dois. CD, e-commerce e previsão de demanda fora."),
    (F, "Perfeito."),
    (L, "Pendências: Marcos manda a lista de sazonais e a planilha da curva. Fernanda confirma a regra do Norte e de Pelotas e "
        "Rio Grande com a diretoria, e manda a lista de gerentes pro Diego. Paula vê o estoque reservado e a carga histórica. "
        "E eu confirmo o limite do conector com o Diego."),
    (F, "É isso. Obrigada, pessoal."),
    (L, "Obrigado a todos. Encerramos por aqui."),
    (S, "Tchau, pessoal."),
    # ---------------- depois do encerramento (ruído)
    (F, "Marcos, fica um minuto. Vamos almoçar naquele japonês hoje?"),
    (M, "Bora, meio-dia e meia?"),
    (F, "Fechado. Lucas, pode parar a gravação."),
]


def gerar():
    """Formato Google Meet: cabeçalho, marca de horário a cada ~5 min, 'Nome: fala' e rodapé."""
    participantes = list(dict.fromkeys(q for q, _ in FALAS if q != "PAUSA"))
    corpo, t, proxima_marca = [], 0.0, 0.0
    for quem, texto in FALAS:
        if quem == "PAUSA":
            t += texto
            continue
        if t >= proxima_marca:
            corpo += ["", f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d}", ""]
            proxima_marca = t + 300
        corpo.append(f"{quem}: {texto}")
        t += len(texto.split()) / 1.7 + 4.0  # ritmo de reunião: fala + pausa entre turnos
    fmt = lambda s: f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d}"
    cab = ["Levantamento de Requisitos - Painel de Ruptura de Estoque (2026-12-07 09:30 GMT-3) - Transcrição", "",
           "Participantes", ", ".join(participantes), "", "Transcrição"]
    rod = ["", f"A reunião terminou após {fmt(t)} 👋", "",
           "Esta transcrição editável foi gerada por computador e pode conter erros. "
           "As pessoas também podem alterar o texto depois que ele foi criado."]
    return "\n".join(cab + corpo + rod) + "\n", t


if __name__ == "__main__":
    vtt, fim = gerar()
    saida = Path(__file__).with_name("reuniao-ruptura.txt")
    saida.write_text(vtt, encoding="utf-8")
    print(f"OK: {saida.name}, {len(FALAS)} falas, duração {int(fim // 60)} min {int(fim % 60)} s")
