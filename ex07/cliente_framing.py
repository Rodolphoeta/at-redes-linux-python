import json
import socket
import struct
import time

HOST = "127.0.0.1"
PORT = 9007


def ler_resposta(sock):
    cab = b""
    while len(cab) < 4:
        p = sock.recv(4 - len(cab))
        if not p:
            return None
        cab += p
    tam = struct.unpack("!I", cab)[0]
    dados = b""
    while len(dados) < tam:
        p = sock.recv(tam - len(dados))
        if not p:
            break
        dados += p
    return json.loads(dados.decode("utf-8"))


def main():
    print("=== [CLIENTE] Sessao 1: Multiplas mensagens validas na mesma conexao ===")
    with socket.create_connection((HOST, PORT), timeout=3) as s1:
        for texto in [
            "Mensagem 01: Hello framing TCP",
            "Mensagem 02: Segunda mensagem na mesma sessao TCP",
        ]:
            payload = texto.encode("utf-8")
            frame = struct.pack("!I", len(payload)) + payload
            s1.sendall(frame)
            resp = ler_resposta(s1)
            print(f"Enviado ({len(payload)}B) -> Resposta servidor: {resp}")
            time.sleep(0.15)

    time.sleep(0.2)

    print("\n=== [CLIENTE] Sessao 2: Simulacao de inconsistencia (declarado=120B, enviado=29B) ===")
    with socket.create_connection((HOST, PORT), timeout=3) as s2:
        payload_incompleto = b"Payload truncado proposital"
        tamanho_falso = 120
        frame_invalido = struct.pack("!I", tamanho_falso) + payload_incompleto
        s2.sendall(frame_invalido)
        s2.shutdown(socket.SHUT_WR)
        resp_erro = ler_resposta(s2)
        print(f"Enviado (declarado={tamanho_falso}B, real={len(payload_incompleto)}B) -> Resposta servidor: {resp_erro}")


if __name__ == "__main__":
    main()
