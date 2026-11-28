import warnings

import pika

warnings.filterwarnings("ignore", category=DeprecationWarning)

SERVIDOR = "localhost"   # <-- troque pelo IP do computador onde o RabbitMQ esta rodando (ex.: "100.64.0.5")
USUARIO = "aluno"
SENHA = "aluno123"


def conectar():
    credenciais = pika.PlainCredentials(USUARIO, SENHA)
    return pika.BlockingConnection(pika.ConnectionParameters(SERVIDOR, credentials=credenciais))
