# Runbook de Validação de Conectividade do Host Linux

## 1. Identificação do Hostname
* **Objetivo da verificação:** Confirmar o nome de identificação do nó na rede local e no sistema operacional.
* **Comando Linux utilizado:** `hostnamectl`
* **Evidência esperada:** Exibição do campo `Static hostname` configurado e informações básicas do kernel/SO.
* **Critério de Passou/Falhou:**
  * **Passou:** Retorna um hostname válido e não vazio.
  * **Falhou:** Comando retorna erro ou hostname indefinido (`localhost` genérico sem identificação em ambiente gerenciado).

## 2. Interfaces de Rede (IPv4 e IPv6)
* **Objetivo da verificação:** Verificar se as interfaces de rede estão ativas (`UP`) e possuem endereços IPv4 e IPv6 atribuídos.
* **Comando Linux utilizado:** `ip -br address`
* **Evidência esperada:** Interface loopback (`lo`) com `127.0.0.1/8` e `::1/128`, e interface principal (ex.: `ens33` ou `eth0`) no estado `UP` com endereço IPv4 válido e endereço IPv6 (`fe80::...` ou global).
* **Critério de Passou/Falhou:**
  * **Passou:** Interface física/virtual em estado `UP` com IPv4 e IPv6 atribuídos.
  * **Falhou:** Interface em estado `DOWN` ou ausência de endereçamento IPv4/IPv6.

## 3. Rota Default (Gateway Padrão)
* **Objetivo da verificação:** Validar se o kernel possui uma rota padrão configurada para encaminhar pacotes destinados a redes externas.
* **Comando Linux utilizado:** `ip route show default`
* **Evidência esperada:** Linha iniciada por `default via <IP_DO_GATEWAY> dev <INTERFACE>`.
* **Critério de Passou/Falhou:**
  * **Passou:** Existe ao menos uma rota `default` apontando para um gateway alcançável na interface ativa.
  * **Falhou:** Saída vazia (sem rota padrão definida), impedindo comunicação fora da sub-rede local.

## 4. Resolução de Nomes (DNS)
* **Objetivo da verificação:** Comprovar que o host consegue consultar servidores DNS e traduzir nomes de domínio em endereços IPv4 e IPv6.
* **Comando Linux utilizado:** `getent ahosts google.com`
* **Evidência esperada:** Lista de endereços IPv4 e IPv6 associados ao domínio `google.com` com sockets `STREAM`.
* **Critério de Passou/Falhou:**
  * **Passou:** Retorna endereços IP válidos para o domínio consultado sem timeout.
  * **Falhou:** Nenhuma saída retornada ou erro de resolução de nome.

## 5. Portas TCP em Escuta
* **Objetivo da verificação:** Auditar quais serviços locais estão aguardando conexões TCP e verificar exposição indevida.
* **Comando Linux utilizado:** `ss -tlnp`
* **Evidência esperada:** Tabela listando sockets TCP no estado `LISTEN`, portas locais (`Local Address:Port`) e processos associados.
* **Critério de Passou/Falhou:**
  * **Passou:** Apenas serviços esperados (ex.: SSH na porta 22 ou resolvedor local na 53) aparecem em estado `LISTEN`.
  * **Falhou:** Serviços críticos ausentes ou portas desconhecidas expostas em `0.0.0.0` / `::`.

---

## Evidências Reais Coletadas na Execução
```text
=== [1] HOSTNAME ===
  Static hostname: rfr-VM-Linux
        Icon name: computer-vm
          Chassis: vm 🖴
Chassis Asset Tag: No Asset Tag
       Machine ID: 9865f1d8c7564cfbb01fcebee5c1060f
          Boot ID: 1f6f2367a1124480bf6ecb1d3a2097f2
     AF_VSOCK CID: 3427614317
   Virtualization: vmware
 Operating System: Ubuntu 26.04 LTS
           Kernel: Linux 7.0.0-44-generic
     Architecture: x86-64
  Hardware Vendor: VMware, Inc.
   Hardware Model: VMware Virtual Platform
 Hardware Version: None
 Firmware Version: 6.00
    Firmware Date: Tue 2026-02-17
     Firmware Age: 9month 3w 6d

=== [2] IPV4 E IPV6 ===
lo               UNKNOWN        127.0.0.1/8 ::1/128 
ens33            UP             192.168.244.129/24 fe80::20c:29ff:fe4d:3e6d/64 
docker0          DOWN           172.17.0.1/16 

=== [3] ROTA DEFAULT ===
default via 192.168.244.2 dev ens33 proto dhcp src 192.168.244.129 metric 100 

=== [4] RESOLUCAO DNS ===
172.217.30.110  STREAM google.com
172.217.30.110  DGRAM  
172.217.30.110  RAW    
2800:3f0:4001:846::200e STREAM 
2800:3f0:4001:846::200e DGRAM  
2800:3f0:4001:846::200e RAW    

=== [5] PORTAS TCP EM ESCUTA ===
State  Recv-Q Send-Q Local Address:Port  Peer Address:PortProcess                         
LISTEN 0      511        127.0.0.1:34979      0.0.0.0:*    users:(("code",pid=4792,fd=45))
LISTEN 0      511        127.0.0.1:43527      0.0.0.0:*    users:(("code",pid=7865,fd=47))
LISTEN 0      4096       127.0.0.1:44163      0.0.0.0:*                                   
LISTEN 0      4096      127.0.0.54:53         0.0.0.0:*                                   
LISTEN 0      4096       127.0.0.1:631        0.0.0.0:*                                   
LISTEN 0      4096   127.0.0.53%lo:53         0.0.0.0:*                                   
LISTEN 0      4096         0.0.0.0:22         0.0.0.0:*                                   
LISTEN 0      4096           [::1]:631           [::]:*                                   
LISTEN 0      4096            [::]:22            [::]:*                                   
```

## Interpretação Técnica
A execução sequencial do runbook demonstrou que o host possui identidade definida, interface de rede operacional com pilha dupla (IPv4 e IPv6) ativa e rota default configurada para o gateway da rede local. A resolução DNS respondeu corretamente convertendo nomes externos em endereços IPv4/IPv6, confirmando conectividade fim a fim. Por fim, a inspeção de sockets via ss evidenciou apenas os serviços locais esperados em estado LISTEN, sem exposição anômala de portas TCP.
