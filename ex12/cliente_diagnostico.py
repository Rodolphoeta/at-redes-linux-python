import json
import socket

HOST = "127.0.0.1"
PORT = 9012
ARQUIVO_SAIDA = "ex12/relatorio_agente.json"


def consultar_agente(payload_dict, timeout_seg=10.0):
    with socket.create_connection((HOST, PORT), timeout=timeout_seg) as sock:
        sock.settimeout(timeout_seg)
        sock.sendall(json.dumps(payload_dict).encode("utf-8"))
        sock.shutdown(socket.SHUT_WR)
        resposta_bytes = bytearray()
        while True:
            pedaco = sock.recv(4096)
            if not pedaco:
                break
            resposta_bytes.extend(pedaco)
    return json.loads(resposta_bytes.decode("utf-8"))


def main():
    print("=== 1. TESTE DE ENTRADA INVALIDA (VALIDACAO E LIMITACAO DE ESCOPO) ===")
    req_invalida = {
        "acao": "diagnostico",
        "dominio": "dominio invalido!!",
        "alvo_scan": "8.8.8.8",
        "portas": [22, 80],
    }
    resp_invalida = consultar_agente(req_invalida)
    print(json.dumps(resp_invalida, ensure_ascii=False, indent=2))

    print("\n=== 2. TESTE DE REQUISICAO VALIDA E GRAVACAO DO RELATORIO EM ARQUIVO ===")
    req_valida = {
        "acao": "diagnostico",
        "dominio": "google.com",
        "alvo_scan": "127.0.0.1",
        "portas": [22, 80, 9012],
    }
    relatorio = consultar_agente(req_valida)
    with open(ARQUIVO_SAIDA, "w", encoding="utf-8") as f:
        json.dump(relatorio, f, ensure_ascii=False, indent=2)
    print(f"Relatorio salvo em '{ARQUIVO_SAIDA}' (status={relatorio.get('status')}).")
    print(json.dumps(relatorio, ensure_ascii=False, indent=2))

    print("\n=== 3. DEMONSTRACAO DE TRATAMENTO DE FALHA / TIMEOUT DE CONEXAO ===")
    try:
        with socket.create_connection(("127.0.0.1", 9999), timeout=0.5):
            pass
    except (ConnectionRefusedError, socket.timeout, OSError) as e:
        print(f"Falha tratada com seguranca e socket encerrado: {type(e).__name__} -> {e}")


if __name__ == "__main__":
    main()
