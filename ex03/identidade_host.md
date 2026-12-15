# Exercício 3 — Identidade Operacional do Host

## 1. Alteração Temporária de Hostname
```text
=== Hostname Original ===
rfr-VM-Linux
=== Hostname Após Alteração Temporária ===
node-distribuido-teste
=== Hostname Após Rollback ===
rfr-VM-Linux
```

## 2. Override Controlado em /etc/hosts e Reversão
```text
=== Antes do Override ===
Host nao encontrado (esperado)
=== Durante o Override (/etc/hosts) ===
ff02::1 ip6-allnodes
ff02::2 ip6-allrouters
127.0.0.55 api-interna.at.local
127.0.0.55      api-interna.at.local
PING api-interna.at.local (127.0.0.55) 56(84) bytes of data.
64 bytes from api-interna.at.local (127.0.0.55): icmp_seq=1 ttl=64 time=0.028 ms
=== Após Reversão do /etc/hosts ===
Override removido com sucesso
```

## 3. Evidências de DHCP (Leases, Ferramentas e Logs)
```text
=== Arquivos de Lease Disponíveis ===
/run/systemd/netif/leases/:
total 0
drwxr-xr-x 2 systemd-network systemd-network 40 Dec 14 21:31 .
drwxr-xr-x 4 systemd-network systemd-network 80 Dec 14 21:31 ..

=== Parâmetros IP/DHCP Ativos na Interface (nmcli / resolvectl) ===
IP4.ADDRESS[1]:                         192.168.244.129/24
IP4.GATEWAY:                            192.168.244.2
IP4.ROUTE[1]:                           dst = 192.168.244.0/24, nh = 0.0.0.0, mt = 100
IP4.ROUTE[2]:                           dst = 0.0.0.0/0, nh = 192.168.244.2, mt = 100
IP4.DNS[1]:                             192.168.244.2
IP4.DOMAIN[1]:                          localdomain
DHCP4.OPTION[1]:                        broadcast_address = 192.168.244.255
DHCP4.OPTION[2]:                        dhcp_client_identifier = 01:00:0c:29:4d:3e:6d
DHCP4.OPTION[3]:                        dhcp_lease_time = 1800
DHCP4.OPTION[4]:                        dhcp_server_identifier = 192.168.244.254
DHCP4.OPTION[5]:                        domain_name = localdomain
DHCP4.OPTION[6]:                        domain_name_servers = 192.168.244.2
DHCP4.OPTION[7]:                        expiry = 1797299154
DHCP4.OPTION[8]:                        ip_address = 192.168.244.129
DHCP4.OPTION[9]:                        next_server = 192.168.244.254
DHCP4.OPTION[10]:                       requested_broadcast_address = 1
DHCP4.OPTION[11]:                       requested_domain_name = 1
DHCP4.OPTION[12]:                       requested_domain_name_servers = 1
DHCP4.OPTION[13]:                       requested_domain_search = 1
DHCP4.OPTION[14]:                       requested_host_name = 1
DHCP4.OPTION[15]:                       requested_interface_mtu = 1
DHCP4.OPTION[16]:                       requested_ms_classless_static_routes = 1
DHCP4.OPTION[17]:                       requested_nis_domain = 1
DHCP4.OPTION[18]:                       requested_nis_servers = 1
DHCP4.OPTION[19]:                       requested_ntp_servers = 1
DHCP4.OPTION[20]:                       requested_rfc3442_classless_static_routes = 1
DHCP4.OPTION[21]:                       requested_root_path = 1
DHCP4.OPTION[22]:                       requested_routers = 1
DHCP4.OPTION[23]:                       requested_static_routes = 1
DHCP4.OPTION[24]:                       requested_subnet_mask = 1
DHCP4.OPTION[25]:                       requested_time_offset = 1
DHCP4.OPTION[26]:                       requested_wpad = 1
DHCP4.OPTION[27]:                       routers = 192.168.244.2
DHCP4.OPTION[28]:                       subnet_mask = 255.255.255.0

=== Logs Recentes de DHCP ===
dez 14 21:31:07 rfr-VM-Linux NetworkManager[1581]: <info>  [1797294667.5338] dhcp: init: Using DHCP client 'internal'
dez 14 21:31:07 rfr-VM-Linux NetworkManager[1581]: <info>  [1797294667.5610] dhcp4 (ens33): activation: beginning transaction (timeout in 45 seconds)
dez 14 21:31:07 rfr-VM-Linux NetworkManager[1581]: <info>  [1797294667.5730] dhcp4 (ens33): state changed new lease, address=192.168.244.129, acd pending
dez 14 21:31:07 rfr-VM-Linux NetworkManager[1581]: <info>  [1797294667.6968] dhcp4 (ens33): state changed new lease, address=192.168.244.129
dez 14 21:45:54 rfr-VM-Linux NetworkManager[1581]: <info>  [1797295554.0932] dhcp4 (ens33): state changed new lease, address=192.168.244.129
dez 14 22:00:54 rfr-VM-Linux NetworkManager[1581]: <info>  [1797296454.0904] dhcp4 (ens33): state changed new lease, address=192.168.244.129
dez 14 22:15:54 rfr-VM-Linux NetworkManager[1581]: <info>  [1797297354.0897] dhcp4 (ens33): state changed new lease, address=192.168.244.129
```

## 4. Análise dos Parâmetros DHCP e Impacto Operacional
* **Parâmetros entregues além do endereço IP:** Máscara de sub-rede (prefixo CIDR), endereço do gateway padrão (roteador), servidores DNS, domínio de busca, identificador do servidor DHCP e tempo de concessão (*lease time*).
* **Impacto da ausência de Gateway:** O host fica isolado apenas na sub-rede local (camada 2/mesmo segmento), perdendo totalmente a comunicação com redes externas, APIs remotas ou repositórios na internet.
* **Impacto da ausência de DNS:** A conectividade IP continua funcionando, porém toda resolução de nomes falha; serviços e aplicações que dependem de domínios (FQDNs) param de localizar bancos de dados, filas e serviços externos.
