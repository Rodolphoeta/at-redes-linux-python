# Exercício 6 — Serviço SSH Validado por Evidência

## 1. Validação do Serviço, Porta, Processo e Acesso Remoto
### a) Estado do serviço SSH
```text
● ssh.service - OpenBSD Secure Shell server
     Loaded: loaded (/usr/lib/systemd/system/ssh.service; enabled; preset: enabled)
     Active: active (running) since Mon 2026-12-14 21:31:07 -03; 1h 24min ago
 Invocation: db48dc6fb9e8419e9d15fcf4c3b3442e
TriggeredBy: ● ssh.socket
       Docs: man:sshd(8)
             man:sshd_config(5)
   Main PID: 1806 (sshd)
      Tasks: 1 (limit: 3826)
     Memory: 1.2M (peak: 2.6M)
        CPU: 23ms
     CGroup: /system.slice/ssh.service
```

### b) e c) Porta em escuta e processo associado
```text
State  Recv-Q Send-Q Local Address:Port  Peer Address:PortProcess                                                 
LISTEN 0      4096         0.0.0.0:22         0.0.0.0:*    users:(("sshd",pid=1806,fd=3),("systemd",pid=1,fd=487))
LISTEN 0      4096            [::]:22            [::]:*    users:(("sshd",pid=1806,fd=4),("systemd",pid=1,fd=494))
```

### d) Execução de comando remoto controlado via SSH
```text
Conexao SSH bem-sucedida:
rfr-VM-Linux
rodolpho
Linux 7.0.0-44-generic
```

## 2. Alteração Mínima e Reversível na Configuração do SSH
### a) Backup do arquivo de configuração
```text
-rw-r--r-- 1 root root 4291 Dec  1 01:30 /etc/ssh/sshd_config
-rw-r--r-- 1 root root 4291 Dec 14 22:55 /etc/ssh/sshd_config.bak
```

### b) Alteração realizada (adição de Banner operacional)
Sintaxe validada com sucesso (sshd -t)
```text
--- /etc/ssh/sshd_config.bak	2026-12-14 22:55:31.063448089 -0300
+++ /etc/ssh/sshd_config	2026-12-14 22:55:31.488323620 -0300
@@ -143,3 +143,4 @@
 #	AllowTcpForwarding no
 #	PermitTTY no
 #	ForceCommand cvs server
+Banner /etc/ssh/banner_teste_at.txt
```

### c) Efeito observado na configuração ativa e na conexão
```text
banner /etc/ssh/banner_teste_at.txt
Warning: Permanently added 'localhost' (ED25519) to the list of known hosts.
AVISO: Ambiente monitorado - Validacao SSH AT Redes
Comando executado apos exibicao do banner
```

### d) Procedimento de Rollback Executado e Comprovação
```text
banner none
Rollback concluido: /etc/ssh/sshd_config restaurado ao estado original.
```
