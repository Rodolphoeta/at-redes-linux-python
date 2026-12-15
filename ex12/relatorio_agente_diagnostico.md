# Exercício 12 — Agente Local de Diagnóstico e Observabilidade

## 1. Logs do Agente TCP
```text
[AGENTE] Servico TCP de diagnostico ativo em 127.0.0.1:9012
[AGENTE] Entrada invalida rejeitada de 127.0.0.1:56420 -> Parametro 'dominio' invalido: 'dominio invalido!!'.
[AGENTE] Requisicao valida recebida de 127.0.0.1:56422 -> iniciando coleta...
[AGENTE] Relatorio JSON enviado com sucesso para 127.0.0.1:56422
```

## 2. Saída do Cliente (Entrada Inválida, Requisição Válida e Tratamento de Falhas)
```text
=== 1. TESTE DE ENTRADA INVALIDA (VALIDACAO E LIMITACAO DE ESCOPO) ===
{
  "status": "ERRO_VALIDACAO",
  "timestamp": "2026-12-14T23:34:41.260336",
  "motivo": "Parametro 'dominio' invalido: 'dominio invalido!!'.",
  "requisicao_recebida": {
    "acao": "diagnostico",
    "dominio": "dominio invalido!!",
    "alvo_scan": "8.8.8.8",
    "portas": [
      22,
      80
    ]
  }
}

=== 2. TESTE DE REQUISICAO VALIDA E GRAVACAO DO RELATORIO EM ARQUIVO ===
Relatorio salvo em 'ex12/relatorio_agente.json' (status=OK).
{
  "status": "OK",
  "timestamp": "2026-12-14T23:34:41.279803",
  "coleta": {
    "a_hostname": "rfr-VM-Linux",
    "b_ipv4_e_ipv6": [
      {
        "interface": "lo",
        "estado": "UNKNOWN",
        "enderecos_ipv4_ipv6": [
          "127.0.0.1/8",
          "::1/128"
        ]
      },
      {
        "interface": "ens33",
        "estado": "UP",
        "enderecos_ipv4_ipv6": [
          "192.168.244.129/24",
          "fe80::20c:29ff:fe4d:3e6d/64"
        ]
      },
      {
        "interface": "docker0",
        "estado": "DOWN",
        "enderecos_ipv4_ipv6": [
          "172.17.0.1/16"
        ]
      }
    ],
    "c_rota_default": "default via 192.168.244.2 dev ens33 proto dhcp src 192.168.244.129 metric 100",
    "d_portas_em_escuta": [
      "127.0.0.1:34979",
      "127.0.0.1:43527",
      "127.0.0.1:44163",
      "127.0.0.54:53",
      "127.0.0.1:631",
      "127.0.0.1:9012",
      "127.0.0.53%lo:53",
      "0.0.0.0:22",
      "[::1]:631",
      "[::]:22"
    ],
    "e_associacao_porta_processo": [
      {
        "endereco_local": "127.0.0.1:34979",
        "processo": "users:((\"code\",pid=4792,fd=45))"
      },
      {
        "endereco_local": "127.0.0.1:43527",
        "processo": "users:((\"code\",pid=7865,fd=47))"
      },
      {
        "endereco_local": "127.0.0.1:44163",
        "processo": "users:((\"containerd\",pid=1789,fd=11))"
      },
      {
        "endereco_local": "127.0.0.54:53",
        "processo": "users:((\"systemd-resolve\",pid=591,fd=19))"
      },
      {
        "endereco_local": "127.0.0.1:631",
        "processo": "users:((\"cupsd\",pid=22468,fd=7))"
      },
      {
        "endereco_local": "127.0.0.1:9012",
        "processo": "users:((\"python\",pid=32817,fd=4))"
      },
      {
        "endereco_local": "127.0.0.53%lo:53",
        "processo": "users:((\"systemd-resolve\",pid=591,fd=17))"
      },
      {
        "endereco_local": "0.0.0.0:22",
        "processo": "users:((\"sshd\",pid=30458,fd=3),(\"systemd\",pid=1,fd=487))"
      },
      {
        "endereco_local": "[::1]:631",
        "processo": "users:((\"cupsd\",pid=22468,fd=6))"
      },
      {
        "endereco_local": "[::]:22",
        "processo": "users:((\"sshd\",pid=30458,fd=4),(\"systemd\",pid=1,fd=494))"
      }
    ],
    "f_testes_tcp_locais": [
      {
        "destino": "127.0.0.1:22",
        "status": "CONECTADO"
      },
      {
        "destino": "127.0.0.1:9012",
        "status": "CONECTADO"
      },
      {
        "destino": "127.0.0.1:65432",
        "status": "FALHA (ConnectionRefusedError)"
      }
    ],
    "g_resolucao_dns": {
      "dominio": "google.com",
      "A": [
        "172.217.28.174"
      ],
      "AAAA": [
        "2800:3f0:4001:81c::200e"
      ]
    },
    "h_varredura_tcp_limitada": {
      "alvo_restrito": "127.0.0.1",
      "portas_testadas": [
        22,
        80,
        9012
      ],
      "portas_abertas": [
        22,
        9012
      ],
      "portas_fechadas": [
        80
      ]
    },
    "i_captura_trafego_scapy": {
      "interface": "lo",
      "filtro": "tcp port 9012",
      "pacotes_capturados": 0,
      "bytes_observados": 0,
      "protocolos": {}
    }
  }
}

=== 3. DEMONSTRACAO DE TRATAMENTO DE FALHA / TIMEOUT DE CONEXAO ===
Falha tratada com seguranca e socket encerrado: ConnectionRefusedError -> [Errno 111] Connection refused
```

## 3. Síntese Técnica
Desenvolvi o agente local de diagnóstico sobre sockets TCP (`SOCK_STREAM`) retornando relatórios estruturados em JSON com coleta dinâmica de hostname, endereçamento IPv4/IPv6, rota default, portas em escuta e associação porta/processo via `ss -tlnp`, testes de conectividade TCP locais, resolução DNS (`A`/`AAAA`) com `dnspython`, varredura limitada com `connect_ex()` e captura controlada de pacotes com `scapy`. Implementei validação estrita de parâmetros e restrição de escopo (limitando varreduras exclusivamente a `127.0.0.1`/`localhost` e no máximo 10 portas), timeouts configuráveis, tratamento de exceções e encerramento garantido dos sockets via blocos `with` e `finally`, registrando tanto a rejeição controlada de entradas inválidas quanto a gravação do relatório completo em `ex12/relatorio_agente.json`.
