# RabbitMQ (AMQP) - pika

    docker compose up -d        # painel: http://localhost:15672 (guest/guest)
    pip install -r requirements.txt

Cada item do trabalho e um unico comando:

| Item | Comando |
|---|---|
| Roteamento (direct, fanout, topic, headers) | `python demo_roteamento.py` |
| Balanceamento (round-robin e ponderado)     | `python demo_balanceamento.py` |
| Persistente x transiente                    | `python persistencia.py enviar` -> `docker compose restart rabbitmq` -> `python persistencia.py ler` |
| Com e sem confirmacao de recebimento        | `python demo_confirmacao.py` |
| Prioridade nas filas                        | `python prioridade.py enviar` -> `python prioridade.py ler` |

Painel de administracao (filas e mensagens em tempo real): http://localhost:15672

## Dois computadores (ex.: via VPN)

Edite `comum.py` e troque `SERVIDOR = "localhost"` pelo IP do computador do servidor (so no computador do cliente).
No computador do servidor: `docker compose up -d` e libere as portas 5672 e 15672 no firewall.
Usuario/senha: aluno / aluno123 (o 'guest' so aceita conexoes locais). Se o broker ja rodou antes com outro usuario: `docker compose down -v`.
