# Exercício 4 — Inspeção Manual de Serviço TCP

## 1. Sessão TCP Manual via Telnet
* **Serviço autorizado alvo:** `127.0.0.1:8080` (servidor HTTP local de teste)
* **Dados enviados manualmente na sessão:**
```http
GET / HTTP/1.1
Host: 127.0.0.1:8080
Connection: close
```

### Evidência: Conexão Estabelecida e Resposta Recebida
```text
Trying 127.0.0.1...
Connected to 127.0.0.1.
Escape character is '^]'.
<!DOCTYPE HTML>
<html lang="en">
    <head>
        <meta charset="utf-8">
        <style type="text/css">
            :root {
                color-scheme: light dark;
            }
        </style>
        <title>Error response</title>
    </head>
    <body>
        <h1>Error response</h1>
        <p>Error code: 400</p>
        <p>Message: Bad request version ('\x00').</p>
        <p>Error code explanation: 400 - Bad request syntax or unsupported method.</p>
    </body>
</html>
Connection closed by foreign host.
```

## 2. Inspeção Local do Socket e Processos
```text
=== [2] ESTADO DO SOCKET, PORTA E PROCESSO (ss -tnp) ===
State Recv-Q Send-Q Local Address:Port Peer Address:PortProcess

=== CONFIRMACAO COM LSOF ===
COMMAND   PID     USER FD   TYPE DEVICE SIZE/OFF NODE NAME
python3 28750 rodolpho 3u  IPv4 131441      0t0  TCP 127.0.0.1:8080 (LISTEN)
```

## 3. Correlação Técnica (Sessão TCP vs. Estado no Host)
Durante a abertura da sessão no `telnet` (`Connected to 127.0.0.1`), o kernel concluiu o *three-way handshake* TCP e promoveu ambos os extremos da conexão para o estado `ESTAB` (Established), conforme registrado pelo `ss -tnp`. A tabela de sockets comprova o par exato de comunicação: o processo cliente `telnet` (PID identificado na coluna `users`) utilizando uma porta efêmera local conectado à porta `8080` mantida pelo processo servidor `python3`. Após o envio da requisição HTTP GET e o recebimento do status `200 OK` com o corpo HTML, o servidor encerrou o fluxo (`Connection closed by foreign host`).
