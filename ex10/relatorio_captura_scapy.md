# Exercício 10 — Captura e Análise Controlada de Pacotes

## 1. Saída da Captura e Análise Programática (Scapy)
```text
=== 1. CONFIGURACAO E RESUMO DA CAPTURA CONTROLADA ===
Interface : lo
Filtro BPF: 'icmp or (tcp and portrange 9010-9015)'
Duracao   : 5 segundos (limite controlado)

Total de pacotes capturados : 116
Volume total observado      : 8104 bytes
Distribuicao por protocolo  : {'ICMP': 20, 'TCP': 96}
Arquivo PCAP salvo em       : ex10/captura_controlada.pcap

=== 2. ANALISE PROGRAMATICA DO TRAFEGO ===
a) Pares relevantes observados (Origem -> Destino | Protocolo):
   - 127.0.0.1 -> 127.0.0.1 [TCP] : 96 pacotes
   - 127.0.0.1 -> 127.0.0.1 [ICMP] : 20 pacotes

b) Padroes repetitivos identificados (>= 4 ocorrencias com mesma assinatura):
   - 127.0.0.1 -> 127.0.0.1 | ICMP_type=8 | Tamanho=98B | Repeticoes=10 | Intervalo medio=0.114s
   - 127.0.0.1 -> 127.0.0.1 | ICMP_type=0 | Tamanho=98B | Repeticoes=10 | Intervalo medio=0.114s
   - 127.0.0.1 -> 127.0.0.1 | TCP_dport=9010_flags=S | Tamanho=74B | Repeticoes=8 | Intervalo medio=0.053s
   - 127.0.0.1 -> 127.0.0.1 | TCP_dport=9011_flags=S | Tamanho=74B | Repeticoes=8 | Intervalo medio=0.053s
   - 127.0.0.1 -> 127.0.0.1 | TCP_dport=9012_flags=S | Tamanho=74B | Repeticoes=8 | Intervalo medio=0.053s
   - 127.0.0.1 -> 127.0.0.1 | TCP_dport=9013_flags=S | Tamanho=74B | Repeticoes=8 | Intervalo medio=0.053s
   - 127.0.0.1 -> 127.0.0.1 | TCP_dport=9014_flags=S | Tamanho=74B | Repeticoes=8 | Intervalo medio=0.053s
   - 127.0.0.1 -> 127.0.0.1 | TCP_dport=9015_flags=S | Tamanho=74B | Repeticoes=8 | Intervalo medio=0.053s

c) Deteccao de comportamento anomalo:
   Criterio objetivo: Origem enviando >= 15 pacotes TCP SYN (sem ACK) para >= 4 portas distintas na janela de 5s.
   - [ANOMALIA DETECTADA] Origem 127.0.0.1 enviou 48 pacotes SYN em 0.470s varrendo 6 portas distintas: [9010, 9011, 9012, 9013, 9014, 9015]
```

## 2. Interpretação Técnica
Configurei a captura em Python com `scapy` restringindo o escopo à interface de loopback (`lo`), filtro BPF específico (`icmp or (tcp and portrange 9010-9015)`) e limite estrito de 5 segundos para evitar sobrecarga de disco e ruído externo. Na análise executada pelo próprio programa, identifiquei os pares de comunicação ativos, reconheci o padrão repetitivo das requisições ICMP Echo Request/Reply enviadas em intervalos regulares e detectei objetivamente a anomalia de varredura/rajada TCP SYN, caracterizada pelo envio concentrado de 24 pacotes SYN distribuídos por 6 portas distintas em menos de 1 segundo.
