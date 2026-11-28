"""Demonstra os 4 tipos de exchange (direct, fanout, topic, headers) em uma unica execucao."""
import pika
from comum import conectar

con = conectar()
ch = con.channel()


def preparar(tipo, ligacoes):
    """Cria a exchange e uma fila para cada ligacao. ligacoes = {fila: (routing_key, headers)}"""
    ch.exchange_declare(exchange=f"ex_{tipo}", exchange_type=tipo)
    for fila, (chave, args) in ligacoes.items():
        ch.queue_delete(fila)
        ch.queue_declare(fila)
        ch.queue_bind(fila, f"ex_{tipo}", routing_key=chave, arguments=args)


def publicar(tipo, chave, texto, headers=None):
    ch.basic_publish(f"ex_{tipo}", chave, texto.encode(), pika.BasicProperties(headers=headers))
    print(f"  enviada  chave='{chave}' {headers or ''} -> {texto}")


def mostrar(filas):
    for fila in filas:
        recebidas = []
        while True:
            m, _, corpo = ch.basic_get(fila, auto_ack=True)
            if not m:
                break
            recebidas.append(corpo.decode())
        print(f"  {fila:<12} recebeu: {recebidas if recebidas else 'nada'}")


print("\n=== DIRECT: chave exata ===")
preparar("direct", {"q_erro": ("erro", None), "q_info": ("info", None)})
publicar("direct", "info", "log de info")
publicar("direct", "erro", "log de erro")
publicar("direct", "aviso", "log de aviso (nenhuma fila com essa chave)")
mostrar(["q_erro", "q_info"])

print("\n=== FANOUT: todas as filas, ignora a chave ===")
preparar("fanout", {"q_a": ("", None), "q_b": ("", None)})
publicar("fanout", "", "broadcast 1")
publicar("fanout", "", "broadcast 2")
mostrar(["q_a", "q_b"])

print("\n=== TOPIC: padroes com * e # ===")
preparar("topic", {"q_erros": ("*.erro", None), "q_pagamento": ("pagamento.#", None)})
for chave in ["pagamento.erro", "pagamento.ok", "estoque.erro", "estoque.ok"]:
    publicar("topic", chave, f"evento {chave}")
mostrar(["q_erros", "q_pagamento"])

print("\n=== HEADERS: roteia pelos cabecalhos ===")
preparar("headers", {
    "q_pdf": ("", {"x-match": "all", "formato": "pdf"}),
    "q_csv": ("", {"x-match": "all", "formato": "csv"}),
})
publicar("headers", "", "relatorio em PDF", {"formato": "pdf"})
publicar("headers", "", "relatorio em CSV", {"formato": "csv"})
mostrar(["q_pdf", "q_csv"])

con.close()
