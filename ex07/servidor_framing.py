import json
import socket
import struct
from datetime import datetime

HOST = "127.0.0.1"
PORT = 9007


def recv_exato(conn, tamanho):
    dados = bytearray()
    while len(dados) < tamanho:
        pedaco = conn.recv(tamanho - len(dados))
        if not pedaco:
            return bytes(dados), False
        dados.extend(pedaco)
    return bytes(dados), True


def enviar_json_framed(conn, objeto):
    corpo = json.dumps(objeto, ensure_ascii=False).encode("utf-8")
    cabecalho = struct.pack("!I", len(corpo))
    conn.sendall(cabecalho + corpo)


def atender_cliente(conn, addr):
    print(f"[{datetime.now().isoformat()}] Conexao estabelecida com {addr[0]}:{addr[1]}", flush=True)
    msg_num = 0
    try:
        while True:
            cabecalho, ok_cab = recv_exato(conn, 4)
            if len(cabecalho) == 0:
                print(f"[{datetime.now().isoformat()}] Cliente {addr[1]} encerrou a conexao.", flush=True)
                break
            if not ok_cab:
                erro = {
                    "status": "ERRO",
                    "motivo": "Cabecalho de tamanho incompleto",
                    "bytes_cabecalho": len(cabecalho),
                }
                print(f"[EVENTO_SERVIDOR] ERRO cabecalho incompleto de {addr[1]}: {erro}", flush=True)
                enviar_json_framed(conn, erro)
                break

            tamanho_declarado = struct.unpack("!I", cabecalho)[0]
            payload, ok_payload = recv_exato(conn, tamanho_declarado)
            tamanho_recebido = len(payload)

            if not ok_payload or tamanho_recebido != tamanho_declarado:
                erro = {
                    "status": "ERRO",
                    "motivo": "Inconsistencia entre tamanho declarado e recebido",
                    "tamanho_declarado": tamanho_declarado,
                    "tamanho_recebido": tamanho_recebido,
                }
                print(f"[EVENTO_SERVIDOR] INCONSISTENCIA detectada (porta cliente {addr[1]}): {erro}", flush=True)
                enviar_json_framed(conn, erro)
                break

            msg_num += 1
            texto = payload.decode("utf-8", errors="replace")
            resposta = {
                "status": "OK",
                "mensagem_seq": msg_num,
                "tamanho_declarado": tamanho_declarado,
                "tamanho_recebido": tamanho_recebido,
                "conteudo_recebido": texto,
            }
            print(
                f"[EVENTO_SERVIDOR] OK msg #{msg_num} (porta cliente {addr[1]}): "
                f"declarado={tamanho_declarado}B, recebido={tamanho_recebido}B",
                flush=True,
            )
            enviar_json_framed(conn, resposta)
    finally:
        conn.close()


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen(5)
        print(f"Servidor TCP com framing escutando em {HOST}:{PORT}...", flush=True)
        while True:
            conn, addr = srv.accept()
            atender_cliente(conn, addr)


if __name__ == "__main__":
    main()
