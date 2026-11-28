"""Com e sem confirmacao de recebimento, em uma unica execucao.
- Produtor: publisher confirms (o broker confirma que recebeu cada mensagem).
- Consumidor SEM confirmacao (auto_ack): se cair, as mensagens ja entregues se perdem.
- Consumidor COM confirmacao (ack manual): se cair sem confirmar, a mensagem volta para a fila."""
import pika
from comum import conectar

FILA = "fila_ack"


def enviar():
    con = conectar()
    ch = con.channel()
    ch.queue_delete(FILA)
    ch.queue_declare(FILA)
    ch.confirm_delivery()
    for i in range(1, 6):
        ch.basic_publish("", FILA, f"pedido {i}".encode(), mandatory=True)
        print(f"  pedido {i}: broker CONFIRMOU o recebimento")
    con.close()


def consumir_e_cair(auto_ack):
    """Consome ate o pedido 3 e 'cai' (fecha a conexao sem confirmar o 3)."""
    con = conectar()
    ch = con.channel()
    for m, _, corpo in ch.consume(FILA, auto_ack=auto_ack, inactivity_timeout=2):
        if m is None:
            break
        txt = corpo.decode()
        if txt == "pedido 3":
            print(f"  consumidor recebeu {txt} e CAIU antes de confirmar!")
            break
        print(f"  consumidor processou {txt}" + ("" if auto_ack else " e enviou ack"))
        if not auto_ack:
            ch.basic_ack(m.delivery_tag)
    con.close()   # queda abrupta: o que nao foi confirmado volta para a fila (se houver ack manual)


def ler_restante():
    con = conectar()
    ch = con.channel()
    restantes = []
    while True:
        m, _, corpo = ch.basic_get(FILA, auto_ack=False)
        if not m:
            break
        restantes.append(f"{corpo.decode()} (redelivered={m.redelivered})")
        ch.basic_ack(m.delivery_tag)
    con.close()
    return restantes


print("\n=== SEM CONFIRMACAO (auto_ack) ===")
enviar()
consumir_e_cair(auto_ack=True)
print("  mensagens que sobraram na fila:", ler_restante() or "NENHUMA - pedidos 3, 4 e 5 foram perdidos")

print("\n=== COM CONFIRMACAO (ack manual) ===")
enviar()
consumir_e_cair(auto_ack=False)
print("  mensagens que voltaram para a fila:", ler_restante())
