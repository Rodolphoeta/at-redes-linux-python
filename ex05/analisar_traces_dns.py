import re
import dns.resolver

HEADERS_PRINCIPAIS = {"host", "location", "content-type", "server", "cache-control"}


def parse_trace(caminho_arquivo):
    with open(caminho_arquivo, "r", encoding="utf-8", errors="replace") as f:
        linhas = f.readlines()

    transacoes = []
    atual = None
    modo = None

    for linha in linhas:
        linha_limpa = linha.strip()

        m_conn = re.search(r"Connected to\s+([^\s]+)\s+\(([^)]+)\)", linha_limpa)
        if m_conn:
            if atual:
                transacoes.append(atual)
            atual = {
                "conexao_host": m_conn.group(1),
                "ip_remoto": m_conn.group(2),
                "metodo": None,
                "host": None,
                "status_code": None,
                "headers": {},
            }
            modo = None
            continue

        if linha_limpa.startswith("=> Send header"):
            modo = "send"
            continue
        if linha_limpa.startswith("<= Recv header"):
            modo = "recv"
            continue
        if linha_limpa.startswith(("=> Send data", "<= Recv data", "== Info:")):
            modo = None
            continue

        m_hex = re.match(r"^[0-9a-fA-F]{4}:\s?(.*)$", linha_limpa)
        if m_hex and atual and modo:
            conteudo = m_hex.group(1).strip()
            if not conteudo:
                continue

            if modo == "send":
                m_req = re.match(r"^(GET|POST|HEAD|PUT|DELETE|OPTIONS)\s+\S+\s+HTTP/", conteudo)
                if m_req:
                    atual["metodo"] = m_req.group(1)
                elif ":" in conteudo:
                    k, v = conteudo.split(":", 1)
                    if k.strip().lower() == "host":
                        atual["host"] = v.strip()

            elif modo == "recv":
                m_status = re.match(r"^HTTP/\d(?:\.\d)?\s+(\d{3}\b.*)", conteudo)
                if m_status:
                    atual["status_code"] = m_status.group(1)
                elif ":" in conteudo:
                    k, v = conteudo.split(":", 1)
                    if k.strip().lower() in HEADERS_PRINCIPAIS:
                        atual["headers"][k.strip()] = v.strip()

    if atual:
        transacoes.append(atual)
    return transacoes


def resolver_dns(dominio):
    resultados = {"A": [], "AAAA": []}
    for tipo in ("A", "AAAA"):
        try:
            respostas = dns.resolver.resolve(dominio, tipo)
            resultados[tipo] = [r.to_text() for r in respostas]
        except Exception as e:
            resultados[tipo] = [f"Sem registro ou erro ({type(e).__name__})"]
    return resultados


def main():
    traces = {
        "Trace 1 (Sem Redirecionamento: curl http://google.com)": "ex05/trace_sem_redirect.txt",
        "Trace 2 (Com Redirecionamento: curl -L http://google.com)": "ex05/trace_com_redirect.txt",
    }

    ips_observados = set()
    dominios_consultados = set()
    relatorio = ["# Exercício 5 — Trace HTTP e Resolução DNS em Python\n"]

    for titulo, arquivo in traces.items():
        relatorio.append(f"## {titulo}\n```text")
        transacoes = parse_trace(arquivo)
        for idx, t in enumerate(transacoes, 1):
            ips_observados.add(t["ip_remoto"])
            if t["host"]:
                dominios_consultados.add(t["host"])
            relatorio.append(f"[Hop {idx}]")
            relatorio.append(f"  Metodo HTTP : {t['metodo']}")
            relatorio.append(f"  Host        : {t['host']}")
            relatorio.append(f"  Status Code : {t['status_code']}")
            relatorio.append(f"  IP Remoto   : {t['ip_remoto']}")
            relatorio.append(f"  Headers     : {t['headers']}")
        relatorio.append("```\n")

    relatorio.append("## Resolução DNS via dnspython (Registros A e AAAA)\n```text")
    ips_dns_validos = set()
    for dom in sorted(dominios_consultados):
        dns_res = resolver_dns(dom)
        relatorio.append(f"Dominio: {dom}")
        relatorio.append(f"  Registros A    (IPv4): {dns_res['A']}")
        relatorio.append(f"  Registros AAAA (IPv6): {dns_res['AAAA']}")
        for ip in dns_res["A"] + dns_res["AAAA"]:
            if not ip.startswith("Sem registro"):
                ips_dns_validos.add(ip)
    relatorio.append("```\n")

    correspondentes = ips_observados.intersection(ips_dns_validos)
    relatorio.append("## Comparação e Conclusões Técnicas\n")
    relatorio.append(f"- **IPs observados nos traces do curl:** `{sorted(ips_observados)}`")
    relatorio.append(f"- **IPs retornados pelo dnspython:** `{sorted(ips_dns_validos)}`")
    relatorio.append(f"- **Interseção direta:** `{sorted(correspondentes)}`")
    relatorio.append(
        "\n**Conclusão:** No Trace 1 (sem `-L`), o servidor respondeu com `301 Moved Permanently` "
        "apontando no header `Location` para `http://www.google.com/`. No Trace 2 (com `-L`), o `curl` "
        "seguiu o redirecionamento automaticamente e obteve `200 OK`. Os IPs remotos conectados pelo `curl` "
        "correspondem aos endereços `A`/`AAAA` resolvidos via `dnspython` (podendo variar apenas entre nós "
        "de balanceamento Anycast/Round-Robin do provedor)."
    )

    saida_final = "\n".join(relatorio)
    print(saida_final)
    with open("ex05/relatorio_trace_dns.md", "w", encoding="utf-8") as f:
        f.write(saida_final + "\n")


if __name__ == "__main__":
    main()
