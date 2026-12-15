import json
import socket
import time

HOST = "127.0.0.1"
PORT = 9009


def enviar_http(metodo, endpoint, body=None):
    corpo_bytes = body.encode("utf-8") if body else b""
    headers = (
        f"{metodo} {endpoint} HTTP/1.1\r\n"
        f"Host: {HOST}:{PORT}\r\n"
        f"Content-Type: application/json\r\n"
        f"Content-Length: {len(corpo_bytes)}\r\n"
        f"Connection: close\r\n\r\n"
    ).encode("utf-8")

    with socket.create_connection((HOST, PORT), timeout=3) as s:
        s.sendall(headers + corpo_bytes)
        resposta = b""
        while True:
            pedaco = s.recv(4096)
            if not pedaco:
                break
            resposta += pedaco

    linhas = resposta.decode("utf-8", errors="replace").split("\r\n")
    status_line = linhas[0]
    corpo_resp = linhas[-1]
    print(f"{metodo:6s} {endpoint:12s} -> {status_line} | {corpo_resp}")


def main():
    testes = [
        ("GET", "/", None),
        ("GET", "/status", None),
        ("GET", "/status", None),
        ("GET", "/status", None),
        ("POST", "/dados", json.dumps({"sensor": "temp-01", "valor": 24.5})),
        ("POST", "/dados", "corpo-invalido-nao-json"),
        ("DELETE", "/status", None),
        ("PUT", "/dados", json.dumps({"teste": 1})),
        ("GET", "/admin", None),
        ("GET", "/.env", None),
        ("GET", "/wp-login.php", None),
    ]
    for metodo, endpoint, body in testes:
        enviar_http(metodo, endpoint, body)
        time.sleep(0.08)


if __name__ == "__main__":
    main()
