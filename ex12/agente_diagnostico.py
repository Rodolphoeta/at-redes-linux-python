import json
import re
import socket
import subprocess
from collections import Counter
from datetime import datetime
import dns.resolver
from scapy.all import IP, TCP, sniff

HOST = "127.0.0.1"
PORT = 9012
ALVOS_PERMITIDOS = {"127.0.0.1", "localhost"}
MAX_PORTAS_SCAN = 10


def coletar_hostname():
    return socket.gethostname()


def coletar_ips():
    saida = subprocess.check_output(["ip", "-br", "address"], text=True)
    interfaces = []
    for linha in saida.strip().splitlines():
        partes = linha.split()
        if len(partes) >= 2:
            interfaces.append({
                "interface": partes[0],
                "estado": partes[1],
                "enderecos_ipv4_ipv6": partes[2:],
            })
    return interfaces


def coletar_rota_default():
    saida = subprocess.check_output(["ip", "route", "show", "default"], text=True).strip()
    return saida if saida else "Nenhuma rota default configurada"


def coletar_portas_e_processos():
    saida = subprocess.check_output(["ss", "-tlnp"], text=True)
    portas_escuta = []
    associacoes = []
    for linha in saida.strip().splitlines()[1:]:
        colunas = linha.split()
        if len(colunas) >= 4:
            local_addr = colunas[3]
            proc_info = colunas[5] if len(colunas) >= 6 else "nao_identificado"
            portas_escuta.append(local_addr)
            associacoes.append({
                "endereco_local": local_addr,
                "processo": proc_info,
            })
    return portas_escuta, associacoes


def executar_testes_tcp_locais():
    alvos_teste = [("127.0.0.1", 22), ("127.0.0.1", PORT), ("127.0.0.1", 65432)]
    resultados = []
    for ip, porta in alvos_teste:
        try:
            with socket.create_connection((ip, porta), timeout=0.5):
                resultados.append({"destino": f"{ip}:{porta}", "status": "CONECTADO"})
        except Exception as e:
            resultados.append({"destino": f"{ip}:{porta}", "status": f"FALHA ({type(e).__name__})"})
    return resultados


def resolver_dns_dnspython(dominio):
    registros = {"dominio": dominio, "A": [], "AAAA": []}
    resolver = dns.resolver.Resolver()
    resolver.lifetime = 2.0
    for tipo in ("A", "AAAA"):
        try:
            ans = resolver.resolve(dominio, tipo)
            registros[tipo] = [r.to_text() for r in ans]
        except Exception as e:
            registros[tipo] = [f"Indisponivel ({type(e).__name__})"]
    return registros


def varredura_tcp_limitada(alvo, portas):
    abertas = []
    fechadas = []
    for porta in portas:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(0.3)
        try:
            codigo = sock.connect_ex((alvo, porta))
            if codigo == 0:
                abertas.append(porta)
            else:
                fechadas.append(porta)
        except Exception:
            fechadas.append(porta)
        finally:
            sock.close()
    return {
        "alvo_restrito": alvo,
        "portas_testadas": portas,
        "portas_abertas": abertas,
        "portas_fechadas": fechadas,
    }


def capturar_trafego_scapy():
    pacotes = sniff(iface="lo", filter=f"tcp port {PORT}", count=4, timeout=1.5)
    protos = Counter()
    total_bytes = 0
    for pkt in pacotes:
        total_bytes += len(pkt)
        if pkt.haslayer(TCP):
            protos["TCP"] += 1
        elif pkt.haslayer(IP):
            protos["IP"] += 1
    return {
        "interface": "lo",
        "filtro": f"tcp port {PORT}",
        "pacotes_capturados": len(pacotes),
        "bytes_observados": total_bytes,
        "protocolos": dict(protos),
    }


def validar_requisicao(req):
    if not isinstance(req, dict):
        return False, "Payload deve ser um objeto JSON."

    if req.get("acao") != "diagnostico":
        return False, f"Acao invalida: '{req.get('acao')}'. Use 'diagnostico'."

    dominio = req.get("dominio", "")
    if not isinstance(dominio, str) or len(dominio) > 100 or not re.match(r"^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", dominio):
        return False, f"Parametro 'dominio' invalido: '{dominio}'."

    alvo = req.get("alvo_scan", "127.0.0.1")
    if alvo not in ALVOS_PERMITIDOS:
        return False, f"Escopo nao autorizado para varredura: '{alvo}'. Permitido apenas {sorted(ALVOS_PERMITIDOS)}."

    portas = req.get("portas", [22, PORT])
    if (
        not isinstance(portas, list)
        or len(portas) == 0
        or len(portas) > MAX_PORTAS_SCAN
        or any(not isinstance(p, int) or p < 1 or p > 65535 for p in portas)
    ):
        return False, f"Lista de portas invalida ou excede o limite de {MAX_PORTAS_SCAN} portas."

    return True, "OK"


def atender_cliente(conn, addr):
    conn.settimeout(5.0)
    try:
        dados = conn.recv(4096)
        if not dados:
            return

        try:
            requisicao = json.loads(dados.decode("utf-8"))
        except json.JSONDecodeError:
            resp = {"status": "ERRO", "motivo": "JSON malformado na requisicao"}
            print(f"[AGENTE] Requisicao invalida (JSON malformado) de {addr[0]}:{addr[1]}", flush=True)
            conn.sendall(json.dumps(resp, ensure_ascii=False).encode("utf-8"))
            return

        valido, msg = validar_requisicao(requisicao)
        if not valido:
            resp = {
                "status": "ERRO_VALIDACAO",
                "timestamp": datetime.now().isoformat(),
                "motivo": msg,
                "requisicao_recebida": requisicao,
            }
            print(f"[AGENTE] Entrada invalida rejeitada de {addr[0]}:{addr[1]} -> {msg}", flush=True)
            conn.sendall(json.dumps(resp, ensure_ascii=False).encode("utf-8"))
            return

        print(f"[AGENTE] Requisicao valida recebida de {addr[0]}:{addr[1]} -> iniciando coleta...", flush=True)
        portas_escuta, associacoes = coletar_portas_e_processos()
        relatorio = {
            "status": "OK",
            "timestamp": datetime.now().isoformat(),
            "coleta": {
                "a_hostname": coletar_hostname(),
                "b_ipv4_e_ipv6": coletar_ips(),
                "c_rota_default": coletar_rota_default(),
                "d_portas_em_escuta": portas_escuta,
                "e_associacao_porta_processo": associacoes,
                "f_testes_tcp_locais": executar_testes_tcp_locais(),
                "g_resolucao_dns": resolver_dns_dnspython(requisicao["dominio"]),
                "h_varredura_tcp_limitada": varredura_tcp_limitada(
                    requisicao["alvo_scan"], requisicao["portas"]
                ),
                "i_captura_trafego_scapy": capturar_trafego_scapy(),
            },
        }
        conn.sendall(json.dumps(relatorio, ensure_ascii=False, indent=2).encode("utf-8"))
        print(f"[AGENTE] Relatorio JSON enviado com sucesso para {addr[0]}:{addr[1]}", flush=True)
    except socket.timeout:
        print(f"[AGENTE] Timeout aguardando dados de {addr[0]}:{addr[1]}", flush=True)
    except Exception as e:
        print(f"[AGENTE] Falha interna tratada: {e}", flush=True)
    finally:
        conn.close()


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen(5)
        print(f"[AGENTE] Servico TCP de diagnostico ativo em {HOST}:{PORT}", flush=True)
        while True:
            conn, addr = srv.accept()
            atender_cliente(conn, addr)


if __name__ == "__main__":
    main()
