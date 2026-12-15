from collections import Counter, defaultdict
from scapy.all import ICMP, IP, TCP, sniff, wrpcap

INTERFACE = "lo"
FILTRO_BPF = "icmp or (tcp and portrange 9010-9015)"
TIMEOUT_SEG = 5
PCAP_SAIDA = "ex10/captura_controlada.pcap"


def executar_captura():
    print("=== 1. CONFIGURACAO E RESUMO DA CAPTURA CONTROLADA ===")
    print(f"Interface : {INTERFACE}")
    print(f"Filtro BPF: '{FILTRO_BPF}'")
    print(f"Duracao   : {TIMEOUT_SEG} segundos (limite controlado)\n")

    pacotes = sniff(iface=INTERFACE, filter=FILTRO_BPF, timeout=TIMEOUT_SEG)
    wrpcap(PCAP_SAIDA, pacotes)

    contagem_proto = Counter()
    total_bytes = 0
    for pkt in pacotes:
        total_bytes += len(pkt)
        if pkt.haslayer(ICMP):
            contagem_proto["ICMP"] += 1
        elif pkt.haslayer(TCP):
            contagem_proto["TCP"] += 1
        else:
            contagem_proto["OUTROS"] += 1

    print(f"Total de pacotes capturados : {len(pacotes)}")
    print(f"Volume total observado      : {total_bytes} bytes")
    print(f"Distribuicao por protocolo  : {dict(contagem_proto)}")
    print(f"Arquivo PCAP salvo em       : {PCAP_SAIDA}\n")
    return pacotes


def analisar_trafego(pacotes):
    print("=== 2. ANALISE PROGRAMATICA DO TRAFEGO ===")

    pares = Counter()
    assinaturas_fluxo = defaultdict(list)
    syn_por_origem = defaultdict(list)
    portas_por_origem = defaultdict(set)

    for pkt in pacotes:
        if not pkt.haslayer(IP):
            continue

        src = pkt[IP].src
        dst = pkt[IP].dst
        ts = float(pkt.time)

        if pkt.haslayer(ICMP):
            tipo_icmp = pkt[ICMP].type
            pares[(src, dst, "ICMP")] += 1
            assinaturas_fluxo[(src, dst, f"ICMP_type={tipo_icmp}", len(pkt))].append(ts)

        elif pkt.haslayer(TCP):
            sport = pkt[TCP].sport
            dport = pkt[TCP].dport
            flags = str(pkt[TCP].flags)
            pares[(src, dst, "TCP")] += 1
            assinaturas_fluxo[(src, dst, f"TCP_dport={dport}_flags={flags}", len(pkt))].append(ts)

            if "S" in flags and "A" not in flags:
                syn_por_origem[src].append(ts)
                portas_por_origem[src].add(dport)

    # a) Pares relevantes observados
    print("a) Pares relevantes observados (Origem -> Destino | Protocolo):")
    for (src, dst, proto), qtd in pares.most_common():
        print(f"   - {src} -> {dst} [{proto}] : {qtd} pacotes")

    # b) Padroes repetitivos (mesma assinatura ocorrendo >= 4 vezes)
    print("\nb) Padroes repetitivos identificados (>= 4 ocorrencias com mesma assinatura):")
    encontrou_repetitivo = False
    for (src, dst, assinatura, tam), tempos in assinaturas_fluxo.items():
        if len(tempos) >= 4:
            encontrou_repetitivo = True
            intervalo_medio = (max(tempos) - min(tempos)) / (len(tempos) - 1)
            print(
                f"   - {src} -> {dst} | {assinatura} | Tamanho={tam}B | "
                f"Repeticoes={len(tempos)} | Intervalo medio={intervalo_medio:.3f}s"
            )
    if not encontrou_repetitivo:
        print("   - Nenhum padrao repetitivo acima do limiar.")

    # c) Comportamento anomalo segundo criterio objetivo
    # Criterio: >= 15 pacotes TCP SYN (sem ACK) E >= 4 portas distintas acessadas pela mesma origem em <= 5s
    print("\nc) Deteccao de comportamento anomalo:")
    print("   Criterio objetivo: Origem enviando >= 15 pacotes TCP SYN (sem ACK) para >= 4 portas distintas na janela de 5s.")
    anomalias_encontradas = 0
    for src, timestamps in syn_por_origem.items():
        portas = sorted(portas_por_origem[src])
        if len(timestamps) >= 15 and len(portas) >= 4:
            anomalias_encontradas += 1
            duracao_rajada = max(timestamps) - min(timestamps)
            print(
                f"   - [ANOMALIA DETECTADA] Origem {src} enviou {len(timestamps)} pacotes SYN "
                f"em {duracao_rajada:.3f}s varrendo {len(portas)} portas distintas: {portas}"
            )
    if anomalias_encontradas == 0:
        print("   - Nenhuma anomalia detectada.")


def main():
    pacotes = executar_captura()
    analisar_trafego(pacotes)


if __name__ == "__main__":
    main()
