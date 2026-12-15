import json
import socket
import sys
from datetime import datetime

HOST = "127.0.0.1"
PORT = 9008


def ts():
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]


def enviar_com_confirmacao(sock, destino, seq, texto, timeout_seg=1.0, max_retransmissoes=3):
    sock.settimeout(timeout_seg)
    for tentativa in range(1, max_retransmissoes + 2):
        mensagem = {
            "seq": seq,
            "tentativa": tentativa,
            "payload": texto,
        }
        acao = "ENVIO ORIGINAL" if tentativa == 1 else f"RETRANSMISSAO #{tentativa - 1}"
        print(
            f"[{ts()}] [CLIENTE UDP] [{acao}] seq={seq} -> '{texto}' (timeout={timeout_seg}s)",
            flush=True,
        )
        sock.sendto(json.dumps(mensagem).encode("utf-8"), destino)

        try:
            dados, _ = sock.recvfrom(4096)
            resposta = json.loads(dados.decode("utf-8"))
            if resposta.get("tipo") == "ACK" and resposta.get("seq") == seq:
                print(
                    f"[{ts()}] [CLIENTE UDP] [CONFIRMACAO RECEBIDA] ACK seq={seq} | status={resposta.get('status')}",
                    flush=True,
                )
                return True
        except socket.timeout:
            print(
                f"[{ts()}] [CLIENTE UDP] [TIMEOUT] Sem ACK para seq={seq} apos {timeout_seg}s.",
                flush=True,
            )

    print(f"[{ts()}] [CLIENTE UDP] [FALHA] Limite de retransmissoes atingido para seq={seq}.", flush=True)
    return False


def main():
    timeout_cfg = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    max_retries = int(sys.argv[2]) if len(sys.argv) > 2 else 3

    mensagens = [
        (1, "Telemetria no-01: CPU 22%"),
        (2, "Telemetria no-01: MEM 61% (cenario com perda/retransmissao)"),
        (3, "Telemetria no-01: DISCO 48%"),
    ]

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as cli:
        for seq, texto in mensagens:
            enviar_com_confirmacao(
                cli,
                (HOST, PORT),
                seq=seq,
                texto=texto,
                timeout_seg=timeout_cfg,
                max_retransmissoes=max_retries,
            )
            print("-" * 60, flush=True)


if __name__ == "__main__":
    main()
