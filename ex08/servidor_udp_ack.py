import json
import socket
from datetime import datetime

HOST = "127.0.0.1"
PORT = 9008


def ts():
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as srv:
        srv.bind((HOST, PORT))
        srv.settimeout(8.0)
        print(f"[{ts()}] [SERVIDOR UDP] Escutando em {HOST}:{PORT}...", flush=True)

        pacotes_perdidos_simulados = set()
        mensagens_entregues = set()

        while True:
            try:
                dados, addr = srv.recvfrom(4096)
            except socket.timeout:
                print(f"[{ts()}] [SERVIDOR UDP] Encerrando por inatividade.", flush=True)
                break

            pacote = json.loads(dados.decode("utf-8"))
            seq = pacote.get("seq")
            tentativa = pacote.get("tentativa")
            payload = pacote.get("payload")

            print(
                f"[{ts()}] [SERVIDOR UDP] Recebido seq={seq} (tentativa={tentativa}) "
                f"de {addr[0]}:{addr[1]} | payload='{payload}'",
                flush=True,
            )

            # Simula perda de pacote/ACK na primeira chegada da mensagem seq=2
            if seq == 2 and seq not in pacotes_perdidos_simulados:
                pacotes_perdidos_simulados.add(seq)
                print(
                    f"[{ts()}] [SERVIDOR UDP] SIMULACAO DE PERDA: ignorando seq={seq} na 1a tentativa (sem envio de ACK).",
                    flush=True,
                )
                continue

            if seq not in mensagens_entregues:
                mensagens_entregues.add(seq)
                status = "PROCESSADO"
            else:
                status = "DUPLICADO_JA_PROCESSADO"

            ack = {
                "tipo": "ACK",
                "seq": seq,
                "status": status,
                "timestamp": ts(),
            }
            srv.sendto(json.dumps(ack).encode("utf-8"), addr)
            print(
                f"[{ts()}] [SERVIDOR UDP] ACK enviado para seq={seq} ({status}) -> {addr[0]}:{addr[1]}",
                flush=True,
            )


if __name__ == "__main__":
    main()
