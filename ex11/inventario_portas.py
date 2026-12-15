import subprocess
import nmap

ALVO = "127.0.0.1"
PORTAS = "1-1024,8000-9000"


def varredura_nmap():
    nm = nmap.PortScanner()
    nm.scan(ALVO, PORTAS, arguments="-sT -sV --version-light")

    print("=== 1. VARREDURA EXTERNA VIA PYTHON-NMAP ===")
    print(f"Escopo restrito : {ALVO} (portas {PORTAS})")
    resultados = []

    for host in nm.all_hosts():
        print(f"Host            : {host} ({nm[host].hostname() or 'localhost'})")
        print(f"Estado do host  : {nm[host].state()}\n")
        for proto in nm[host].all_protocols():
            for porta in sorted(nm[host][proto].keys()):
                info = nm[host][proto][porta]
                estado = info.get("state", "desconhecido")
                servico = info.get("name", "desconhecido")
                produto = info.get("product", "")
                versao = info.get("version", "")
                detalhe = f"{produto} {versao}".strip() or "N/A"
                resultados.append((porta, proto, estado, servico, detalhe))
                print(
                    f"  - Porta {porta}/{proto} | Estado: {estado} | "
                    f"Servico: {servico} | Detalhe: {detalhe}"
                )
    return resultados


def evidencias_internas():
    print("\n=== 2. EVIDENCIAS INTERNAS DO SISTEMA (SS E LSOF) ===")
    print("--- Saida de: sudo ss -tlnp ---")
    ss_out = subprocess.check_output(["sudo", "ss", "-tlnp"], text=True)
    print(ss_out.strip())

    print("\n--- Saida de: sudo lsof -iTCP -sTCP:LISTEN -P -n ---")
    lsof_out = subprocess.check_output(
        ["sudo", "lsof", "-iTCP", "-sTCP:LISTEN", "-P", "-n"], text=True
    )
    print(lsof_out.strip())


def main():
    varredura_nmap()
    evidencias_internas()


if __name__ == "__main__":
    main()
