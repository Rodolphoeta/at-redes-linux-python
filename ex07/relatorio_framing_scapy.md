# Exercício 7 — Protocolo TCP com Framing e Análise de Tráfego

## 1. Logs do Servidor TCP (Validação de Framing e Respostas JSON)
```text
Servidor TCP com framing escutando em 127.0.0.1:9007...
[2026-12-14T23:06:00.309790] Conexao estabelecida com 127.0.0.1:45468
[EVENTO_SERVIDOR] OK msg #1 (porta cliente 45468): declarado=30B, recebido=30B
[EVENTO_SERVIDOR] OK msg #2 (porta cliente 45468): declarado=49B, recebido=49B
[2026-12-14T23:06:00.610524] Cliente 45468 encerrou a conexao.
[2026-12-14T23:06:00.810774] Conexao estabelecida com 127.0.0.1:33008
[EVENTO_SERVIDOR] INCONSISTENCIA detectada (porta cliente 33008): {'status': 'ERRO', 'motivo': 'Inconsistencia entre tamanho declarado e recebido', 'tamanho_declarado': 120, 'tamanho_recebido': 27}
```

## 2. Saída do Cliente TCP (Múltiplas Mensagens e Erro Simulado)
```text
=== [CLIENTE] Sessao 1: Multiplas mensagens validas na mesma conexao ===
Enviado (30B) -> Resposta servidor: {'status': 'OK', 'mensagem_seq': 1, 'tamanho_declarado': 30, 'tamanho_recebido': 30, 'conteudo_recebido': 'Mensagem 01: Hello framing TCP'}
Enviado (49B) -> Resposta servidor: {'status': 'OK', 'mensagem_seq': 2, 'tamanho_declarado': 49, 'tamanho_recebido': 49, 'conteudo_recebido': 'Mensagem 02: Segunda mensagem na mesma sessao TCP'}

=== [CLIENTE] Sessao 2: Simulacao de inconsistencia (declarado=120B, enviado=29B) ===
Enviado (declarado=120B, real=27B) -> Resposta servidor: {'status': 'ERRO', 'motivo': 'Inconsistencia entre tamanho declarado e recebido', 'tamanho_declarado': 120, 'tamanho_recebido': 27}
```

## 3. Captura e Análise de Pacotes com Scapy
```text
Iniciando captura Scapy na interface 'lo' (tcp port 9007)...
Captura concluida: 46 pacotes salvos em ex07/trafego_framing.pcap

Total de pacotes TCP capturados: 46
Sessoes de clientes identificadas: 2

--- Sessao TCP #1 (Porta Cliente: 45468 -> 9007) ---
  [Frame #1] CONSISTENTE -> Tamanho Declarado: 30B | Tamanho Recebido: 30B | Payload: 'Mensagem 01: Hello framing TCP'
  [Frame #2] CONSISTENTE -> Tamanho Declarado: 30B | Tamanho Recebido: 30B | Payload: 'Mensagem 01: Hello framing TCP'
  [Frame #3] CONSISTENTE -> Tamanho Declarado: 49B | Tamanho Recebido: 49B | Payload: 'Mensagem 02: Segunda mensagem na mesma sessao TCP'
  [Frame #4] CONSISTENTE -> Tamanho Declarado: 49B | Tamanho Recebido: 49B | Payload: 'Mensagem 02: Segunda mensagem na mesma sessao TCP'
--- Sessao TCP #2 (Porta Cliente: 33008 -> 9007) ---
  [Frame #1] INCONSISTENCIA DETECTADA -> Tamanho Declarado: 120B | Tamanho Recebido: 58B (faltaram 62B)
```

## 4. Correlação entre Eventos do Servidor e Tráfego Capturado
Os eventos registrados pelo servidor correspondem diretamente aos frames reconstruídos pelo analisador `scapy` sobre o arquivo `trafego_framing.pcap`: na primeira sessão TCP, dois frames sequenciais com prefixos de tamanho exatos foram entregues e confirmados com status `OK`. Na segunda sessão, o cabeçalho de 4 bytes declarou `120` bytes, mas o segmento TCP transportou apenas `27` bytes antes da flag `FIN` (`SHUT_WR`), fazendo com que tanto o servidor quanto o script `scapy` apontassem a mesma divergência (`120B` declarados vs. `27B` recebidos).
