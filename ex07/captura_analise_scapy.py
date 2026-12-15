import struct
import sys
from collections import defaultdict
from scapy.all import TCP, Raw, rdpcap, sniff, wrpcap

PCAP_PATH = "ex07/trafego_framing.pcap"
PORTA_ALVO = 9007


def capturar():
    print(f"Iniciando captura Scapy na interface 'lo' (tcp port {PORTA_ALVO})...", flush=True)
    pacotes = sniff(iface="lo", filter=f"tcp port {PORTA_ALVO}", timeout=4)
    wrpcap(PCAP_PATH, pacotes)
    print(f"Captura concluida: {len(pacotes)} pacotes salvos em {PCAP_PATH}", flush=True)


def analisar():
    pacotes = rdpcap(PCAP_PATH)
    fluxos_cliente = defaultdict(bytearray)

    for pkt in pacotes:
        if pkt.haslayer(TCP) and pkt.haslayer(Raw):
            tcp = pkt[TCP]
            if tcp.dport == PORTA_ALVO:
                fluxos_cliente[tcp.sport].extend(bytes(pkt[Raw].load))

    print(f"Total de pacotes TCP capturados: {len(pacotes)}")
    print(f"Sessoes de clientes identificadas: {len(fluxos_cliente)}\n")

    for idx_sessao, (porta_cli, stream) in enumerate(fluxos_cliente.items(), 1):
        print(f"--- Sessao TCP #{idx_sessao} (Porta Cliente: {porta_cli} -> {PORTA_ALVO}) ---")
        offset = 0
        msg_idx = 0
        while offset < len(stream):
            msg_idx += 1
            restante = len(stream) - offset
            if restante < 4:
                print(f"  [Frame #{msg_idx}] INCONSISTENCIA: cabecalho truncado ({restante} bytes)")
                break
            tamanho_declarado = struct.unpack("!I", stream[offset : offset + 4])[0]
            offset += 4
            bytes_disponiveis = len(stream) - offset
            tamanho_recebido = min(tamanho_declarado, bytes_disponiveis)

            if bytes_disponiveis < tamanho_declarado:
                print(
                    f"  [Frame #{msg_idx}] INCONSISTENCIA DETECTADA -> "
                    f"Tamanho Declarado: {tamanho_declarado}B | Tamanho Recebido: {tamanho_recebido}B "
                    f"(faltaram {tamanho_declarado - tamanho_recebido}B)"
                )
                break
            else:
                conteudo = stream[offset : offset + tamanho_declarado].decode("utf-8", errors="replace")
                print(
                    f"  [Frame #{msg_idx}] CONSISTENTE -> "
                    f"Tamanho Declarado: {tamanho_declarado}B | Tamanho Recebido: {tamanho_recebido}B | "
                    f"Payload: '{conteudo}'"
                )
                offset += tamanho_declarado


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--capturar":
        capturar()
    else:
        analisar()
