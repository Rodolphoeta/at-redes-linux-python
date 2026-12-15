import json
import sys
from collections import Counter, defaultdict
from scapy.all import TCP, Raw, rdpcap, sniff, wrpcap

PCAP_PATH = "ex09/trafego_http.pcap"
LOG_FILE = "ex09/acessos_http.jsonl"
PORTA_ALVO = 9009


def capturar():
    pacotes = sniff(iface="lo", filter=f"tcp port {PORTA_ALVO}", timeout=4)
    wrpcap(PCAP_PATH, pacotes)
    print(f"Captura Scapy concluida: {len(pacotes)} pacotes salvos em {PCAP_PATH}")


def analisar():
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        logs = [json.loads(linha) for linha in f if linha.strip()]

    contagem_endpoints = Counter(item["endpoint"] for item in logs)
    endpoint_mais_acessado, qtd_top = contagem_endpoints.most_common(1)[0]

    metodos_invalidos = [
        item for item in logs if item["status"] == 405 or item["metodo"] not in {"GET", "POST"}
    ]

    # Criterio objetivo de anomalia: varredura de rotas sensiveis/inexistentes (status 404) >= 3 vezes pelo mesmo IP
    acessos_404_por_ip = defaultdict(list)
    for item in logs:
        if item["status"] == 404:
            acessos_404_por_ip[item["ip"]].append(item["endpoint"])

    anomalias = {ip: rotas for ip, rotas in acessos_404_por_ip.items() if len(rotas) >= 3}

    # Conferencia cruzada com pacotes HTTP capturados pelo Scapy
    pacotes = rdpcap(PCAP_PATH)
    reqs_pcap = 0
    resps_pcap = 0
    for pkt in pacotes:
        if pkt.haslayer(TCP) and pkt.haslayer(Raw):
            payload = pkt[Raw].load.decode("utf-8", errors="ignore")
            if pkt[TCP].dport == PORTA_ALVO and any(
                payload.startswith(m) for m in ("GET ", "POST ", "DELETE ", "PUT ", "HEAD ")
            ):
                reqs_pcap += 1
            elif pkt[TCP].sport == PORTA_ALVO and payload.startswith("HTTP/1.1 "):
                resps_pcap += 1

    print("=== ANALISE PROGRAMATICA DOS LOGS E TRAFEGO SCAPY ===")
    print(f"Total de requisicoes registradas nos logs : {len(logs)}")
    print(f"Requisicoes HTTP observadas no PCAP Scapy : {reqs_pcap}")
    print(f"Respostas HTTP observadas no PCAP Scapy   : {resps_pcap}")
    print(f"\na) Endpoint mais acessado: '{endpoint_mais_acessado}' ({qtd_top} acessos)")
    print(f"   Distribuicao completa : {dict(contagem_endpoints)}")
    print(f"\nb) Metodos invalidos detectados ({len(metodos_invalidos)}):")
    for m in metodos_invalidos:
        print(f"   - IP={m['ip']} | Metodo={m['metodo']} | Endpoint={m['endpoint']} | Status={m['status']}")
    print("\nc) Padrao anomalo detectado (Criterio: >= 3 acessos 404/varredura de rotas ocultas pelo mesmo IP):")
    for ip, rotas in anomalias.items():
        print(f"   - ALERTA DE VARREDURA: IP {ip} realizou {len(rotas)} tentativas 404 -> {rotas}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--capturar":
        capturar()
    else:
        analisar()
