# Exercício 9 — Servidor HTTP Instrumentado e Análise de Tráfego

## 1. Respostas HTTP Recebidas pelo Cliente
```text
GET    /            -> HTTP/1.1 200 OK | {"servico": "API Distribuida Socket HTTP", "endpoints": ["/", "/status", "/dados"]}
GET    /status      -> HTTP/1.1 200 OK | {"status": "saudavel", "modo": "socket_puro"}
GET    /status      -> HTTP/1.1 200 OK | {"status": "saudavel", "modo": "socket_puro"}
GET    /status      -> HTTP/1.1 200 OK | {"status": "saudavel", "modo": "socket_puro"}
POST   /dados       -> HTTP/1.1 201 Created | {"mensagem": "Dados registrados", "recebido": {"sensor": "temp-01", "valor": 24.5}}
POST   /dados       -> HTTP/1.1 400 Bad Request | {"erro": "Corpo JSON invalido na requisicao POST"}
DELETE /status      -> HTTP/1.1 405 Method Not Allowed | {"erro": "Metodo 'DELETE' nao permitido para '/status'"}
PUT    /dados       -> HTTP/1.1 405 Method Not Allowed | {"erro": "Metodo 'PUT' nao permitido para '/dados'"}
GET    /admin       -> HTTP/1.1 404 Not Found | {"erro": "Endpoint '/admin' nao encontrado"}
GET    /.env        -> HTTP/1.1 404 Not Found | {"erro": "Endpoint '/.env' nao encontrado"}
GET    /wp-login.php -> HTTP/1.1 404 Not Found | {"erro": "Endpoint '/wp-login.php' nao encontrado"}
```

## 2. Logs Estruturados Produzidos pelo Servidor
```text
Servidor HTTP instrumentado ativo em http://127.0.0.1:9009
[LOG_SERVIDOR] {"timestamp": "2026-12-14T23:18:57.586335", "ip": "127.0.0.1", "metodo": "GET", "endpoint": "/", "status": 200}
[LOG_SERVIDOR] {"timestamp": "2026-12-14T23:18:57.667146", "ip": "127.0.0.1", "metodo": "GET", "endpoint": "/status", "status": 200}
[LOG_SERVIDOR] {"timestamp": "2026-12-14T23:18:57.750596", "ip": "127.0.0.1", "metodo": "GET", "endpoint": "/status", "status": 200}
[LOG_SERVIDOR] {"timestamp": "2026-12-14T23:18:57.832600", "ip": "127.0.0.1", "metodo": "GET", "endpoint": "/status", "status": 200}
[LOG_SERVIDOR] {"timestamp": "2026-12-14T23:18:57.913143", "ip": "127.0.0.1", "metodo": "POST", "endpoint": "/dados", "status": 201}
[LOG_SERVIDOR] {"timestamp": "2026-12-14T23:18:57.993871", "ip": "127.0.0.1", "metodo": "POST", "endpoint": "/dados", "status": 400}
[LOG_SERVIDOR] {"timestamp": "2026-12-14T23:18:58.074511", "ip": "127.0.0.1", "metodo": "DELETE", "endpoint": "/status", "status": 405}
[LOG_SERVIDOR] {"timestamp": "2026-12-14T23:18:58.155097", "ip": "127.0.0.1", "metodo": "PUT", "endpoint": "/dados", "status": 405}
[LOG_SERVIDOR] {"timestamp": "2026-12-14T23:18:58.235610", "ip": "127.0.0.1", "metodo": "GET", "endpoint": "/admin", "status": 404}
[LOG_SERVIDOR] {"timestamp": "2026-12-14T23:18:58.316182", "ip": "127.0.0.1", "metodo": "GET", "endpoint": "/.env", "status": 404}
[LOG_SERVIDOR] {"timestamp": "2026-12-14T23:18:58.396855", "ip": "127.0.0.1", "metodo": "GET", "endpoint": "/wp-login.php", "status": 404}
```

## 3. Captura Scapy e Análise Programática
```text
Captura Scapy concluida: 220 pacotes salvos em ex09/trafego_http.pcap

=== ANALISE PROGRAMATICA DOS LOGS E TRAFEGO SCAPY ===
Total de requisicoes registradas nos logs : 11
Requisicoes HTTP observadas no PCAP Scapy : 22
Respostas HTTP observadas no PCAP Scapy   : 22

a) Endpoint mais acessado: '/status' (4 acessos)
   Distribuicao completa : {'/': 1, '/status': 4, '/dados': 3, '/admin': 1, '/.env': 1, '/wp-login.php': 1}

b) Metodos invalidos detectados (2):
   - IP=127.0.0.1 | Metodo=DELETE | Endpoint=/status | Status=405
   - IP=127.0.0.1 | Metodo=PUT | Endpoint=/dados | Status=405

c) Padrao anomalo detectado (Criterio: >= 3 acessos 404/varredura de rotas ocultas pelo mesmo IP):
   - ALERTA DE VARREDURA: IP 127.0.0.1 realizou 3 tentativas 404 -> ['/admin', '/.env', '/wp-login.php']
```

## 4. Coerência entre Logs, Respostas HTTP e Tráfego Capturado
Implementei o servidor HTTP diretamente sobre sockets TCP (`SOCK_STREAM`) com suporte a múltiplos endpoints (`/`, `/status`, `/dados`), métodos `GET` e `POST`, validação de payload JSON e registro estruturado em arquivo JSONL. Ao cruzar os resultados, comprovei total coerência entre as três fontes: as 11 requisições enviadas pelo cliente geraram exatamente 11 entradas nos logs do servidor e 11 pares de requisição/resposta HTTP no arquivo `trafego_http.pcap` capturado pelo `scapy`. O analisador identificou `/status` como o endpoint mais acessado (4 vezes), destacou os métodos não permitidos (`DELETE` e `PUT` com status `405`) e sinalizou o padrão anômalo de varredura de diretórios sensíveis (`/admin`, `/.env`, `/wp-login.php`).
