"""Balanceamento de carga: round-robin e round-robin ponderado, em uma unica execucao.
Peso N = o consumidor registra N consumidores na mesma fila. Como o broker alterna entre
consumidores, quem tem peso 3 recebe 3x mais mensagens."""
from comum import conectar

TOTAL = 12


def executar(titulo, pesos):
    con = conectar()
    ch = con.channel()
    ch.queue_delete("fila_trabalho")
    ch.queue_declare("fila_trabalho")
    contagem = {nome: 0 for nome in pesos}
    ordem = []

    def cb(ch, method, props, body):
        nome = method.consumer_tag.split("#")[0]
        contagem[nome] += 1
        ordem.append(nome)
        ch.basic_ack(method.delivery_tag)

    for nome, peso in pesos.items():
        for i in range(peso):
            ch.basic_consume("fila_trabalho", cb, consumer_tag=f"{nome}#{i}")
    for i in range(1, TOTAL + 1):
        ch.basic_publish("", "fila_trabalho", f"tarefa {i}".encode())
    while len(ordem) < TOTAL:
        con.process_data_events(time_limit=0.5)

    print(f"\n=== {titulo} ===")
    print("pesos:", pesos)
    print("ordem de entrega:", " ".join(ordem))
    print("total por consumidor:", contagem)
    con.close()


executar("ROUND-ROBIN (A e B iguais)", {"A": 1, "B": 1})
executar("ROUND-ROBIN PONDERADO (A pesa 3x B)", {"A": 3, "B": 1})
