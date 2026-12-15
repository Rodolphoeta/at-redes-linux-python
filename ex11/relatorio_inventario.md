# Exercício 11 — Inventário de Portas e Serviços

## 1. Resultados da Varredura (python-nmap) e Inspeção Interna (ss / lsof)
```text
=== 1. VARREDURA EXTERNA VIA PYTHON-NMAP ===
Escopo restrito : 127.0.0.1 (portas 1-1024,8000-9000)
Host            : 127.0.0.1 (localhost)
Estado do host  : up

  - Porta 22/tcp | Estado: open | Servico: ssh | Detalhe: OpenSSH 10.2p1 Ubuntu 2ubuntu3.8
  - Porta 631/tcp | Estado: open | Servico: ipp | Detalhe: CUPS 2.4
  - Porta 8888/tcp | Estado: open | Servico: http | Detalhe: SimpleHTTPServer 0.6

=== 2. EVIDENCIAS INTERNAS DO SISTEMA (SS E LSOF) ===
--- Saida de: sudo ss -tlnp ---
State  Recv-Q Send-Q Local Address:Port  Peer Address:PortProcess                                                  
LISTEN 0      511        127.0.0.1:34979      0.0.0.0:*    users:(("code",pid=4792,fd=45))                         
LISTEN 0      511        127.0.0.1:43527      0.0.0.0:*    users:(("code",pid=7865,fd=47))                         
LISTEN 0      4096       127.0.0.1:44163      0.0.0.0:*    users:(("containerd",pid=1789,fd=11))                   
LISTEN 0      4096      127.0.0.54:53         0.0.0.0:*    users:(("systemd-resolve",pid=591,fd=19))               
LISTEN 0      4096       127.0.0.1:631        0.0.0.0:*    users:(("cupsd",pid=22468,fd=7))                        
LISTEN 0      5            0.0.0.0:8888       0.0.0.0:*    users:(("python3",pid=32549,fd=3))                      
LISTEN 0      4096   127.0.0.53%lo:53         0.0.0.0:*    users:(("systemd-resolve",pid=591,fd=17))               
LISTEN 0      4096         0.0.0.0:22         0.0.0.0:*    users:(("sshd",pid=30458,fd=3),("systemd",pid=1,fd=487))
LISTEN 0      4096           [::1]:631           [::]:*    users:(("cupsd",pid=22468,fd=6))                        
LISTEN 0      4096            [::]:22            [::]:*    users:(("sshd",pid=30458,fd=4),("systemd",pid=1,fd=494))

--- Saida de: sudo lsof -iTCP -sTCP:LISTEN -P -n ---
COMMAND     PID            USER  FD   TYPE DEVICE SIZE/OFF NODE NAME
systemd       1            root 487u  IPv4  37762      0t0  TCP *:22 (LISTEN)
systemd       1            root 494u  IPv6  37764      0t0  TCP *:22 (LISTEN)
systemd-r   591 systemd-resolve  17u  IPv4  18596      0t0  TCP 127.0.0.53:53 (LISTEN)
systemd-r   591 systemd-resolve  19u  IPv4  18598      0t0  TCP 127.0.0.54:53 (LISTEN)
container  1789            root  11u  IPv4  42212      0t0  TCP 127.0.0.1:44163 (LISTEN)
code       4792        rodolpho  45u  IPv4  59203      0t0  TCP 127.0.0.1:34979 (LISTEN)
code       7865        rodolpho  47u  IPv4  71613      0t0  TCP 127.0.0.1:43527 (LISTEN)
cupsd     22468            root   6u  IPv6 111916      0t0  TCP [::1]:631 (LISTEN)
cupsd     22468            root   7u  IPv4 111917      0t0  TCP 127.0.0.1:631 (LISTEN)
sshd      30458            root   3u  IPv4  37762      0t0  TCP *:22 (LISTEN)
sshd      30458            root   4u  IPv6  37764      0t0  TCP *:22 (LISTEN)
python3   32549        rodolpho   3u  IPv4 152476      0t0  TCP *:8888 (LISTEN)
```

## 2. Correlação de Portas, Exposição Excessiva e Mitigação
* **Correlação entre visão externa e interna:**
  1. **Porta 22/TCP (`ssh`):** Detectada como `open` pelo `python-nmap` e confirmada internamente pelo `ss -tlnp` e `lsof` como o daemon `sshd` (PID vinculado em `0.0.0.0:22` e `[::]:22`).
  2. **Porta 8888/TCP (`http`):** Detectada como `open` pelo `python-nmap` e confirmada internamente pelo `ss`/`lsof` como o processo `python3` escutando em `0.0.0.0:8888`.
* **Exposição excessiva identificada:** O serviço HTTP na porta `8888` está vinculado ao endereço curinga `0.0.0.0` (todas as interfaces de rede) sem autenticação ou criptografia TLS, expondo o diretório local da aplicação para qualquer host da sub-rede.
* **Mitigação concreta:** Restringir o *bind* de serviços internos/administrativos exclusivamente à interface de loopback (`127.0.0.1`), encerrar servidores temporários não utilizados e aplicar regras de firewall local com `ufw` (`sudo ufw default deny incoming` e `sudo ufw allow from <IP_GERENCIA> to any port 22 proto tcp`).
