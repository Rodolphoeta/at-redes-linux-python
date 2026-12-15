import json
import socket
from datetime import datetime

HOST = "127.0.0.1"
PORT = 9009
LOG_FILE = "ex09/acessos_http.jsonl"

STATUS_TEXT = {
    200: "OK",
    201: "Created",
    400: "Bad Request",
    404: "Not Found",
    405: "Method Not Allowed",
}


def registrar_log(ip, metodo, endpoint, status):
    registro = {
        "timestamp": datetime.now().isoformat(),
        "ip": ip,
        "metodo": metodo,
        "endpoint": endpoint,
        "status": status,
    }
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")
    print(f"[LOG_SERVIDOR] {json.dumps(registro, ensure_ascii=False)}", flush=True)


def montar_resposta(status, payload_dict):
    corpo = json.dumps(payload_dict, ensure_ascii=False).encode("utf-8")
    motivo = STATUS_TEXT.get(status, "OK")
    cabecalho = (
        f"HTTP/1.1 {status} {motivo}\r\n"
        f"Content-Type: application/json; charset=utf-8\r\n"
        f"Content-Length: {len(corpo)}\r\n"
        f"Connection: close\r\n\r\n"
    ).encode("utf-8")
    return cabecalho + corpo


def processar_requisicao(raw_bytes, ip_cliente):
    texto = raw_bytes.decode("utf-8", errors="replace")
    partes = texto.split("\r\n\r\n", 1)
    cabecalhos_raw = partes[0].split("\r\n")
    corpo_raw = partes[1] if len(partes) > 1 else ""

    linha_req = cabecalhos_raw[0].split()
    if len(linha_req) < 3 or not linha_req[2].startswith("HTTP/"):
        registrar_log(ip_cliente, "INVALIDO", "/", 400)
        return montar_resposta(400, {"erro": "Linha de requisicao HTTP malformada"})

    metodo, endpoint, _ = linha_req[0], linha_req[1], linha_req[2]

    rotas_validas = {
        "/": ["GET"],
        "/status": ["GET"],
        "/dados": ["POST"],
    }

    if endpoint not in rotas_validas:
        registrar_log(ip_cliente, metodo, endpoint, 404)
        return montar_resposta(404, {"erro": f"Endpoint '{endpoint}' nao encontrado"})

    if metodo not in rotas_validas[endpoint]:
        registrar_log(ip_cliente, metodo, endpoint, 405)
        return montar_resposta(405, {"erro": f"Metodo '{metodo}' nao permitido para '{endpoint}'"})

    if endpoint == "/" and metodo == "GET":
        registrar_log(ip_cliente, metodo, endpoint, 200)
        return montar_resposta(200, {"servico": "API Distribuida Socket HTTP", "endpoints": ["/", "/status", "/dados"]})

    if endpoint == "/status" and metodo == "GET":
        registrar_log(ip_cliente, metodo, endpoint, 200)
        return montar_resposta(200, {"status": "saudavel", "modo": "socket_puro"})

    if endpoint == "/dados" and metodo == "POST":
        try:
            dado_json = json.loads(corpo_raw)
            if not isinstance(dado_json, dict) or not dado_json:
                raise ValueError("JSON vazio ou invalido")
        except Exception:
            registrar_log(ip_cliente, metodo, endpoint, 400)
            return montar_resposta(400, {"erro": "Corpo JSON invalido na requisicao POST"})

        registrar_log(ip_cliente, metodo, endpoint, 201)
        return montar_resposta(201, {"mensagem": "Dados registrados", "recebido": dado_json})


def main():
    open(LOG_FILE, "w", encoding="utf-8").close()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen(10)
        print(f"Servidor HTTP instrumentado ativo em http://{HOST}:{PORT}", flush=True)
        while True:
            conn, addr = srv.accept()
            with conn:
                conn.settimeout(2.0)
                dados = conn.recv(4096)
                if dados:
                    resp = processar_requisicao(dados, addr[0])
                    conn.sendall(resp)


if __name__ == "__main__":
    main()
