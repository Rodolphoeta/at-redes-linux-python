# Exercício 8 — Comunicação UDP com Confirmação e Retransmissão

## 1. Evidências no Cliente UDP (Envio Original, Timeout, Retransmissão e ACK)
```text
[23:14:25.209] [CLIENTE UDP] [ENVIO ORIGINAL] seq=1 -> 'Telemetria no-01: CPU 22%' (timeout=1.0s)
[23:14:25.210] [CLIENTE UDP] [CONFIRMACAO RECEBIDA] ACK seq=1 | status=PROCESSADO
------------------------------------------------------------
[23:14:25.210] [CLIENTE UDP] [ENVIO ORIGINAL] seq=2 -> 'Telemetria no-01: MEM 61% (cenario com perda/retransmissao)' (timeout=1.0s)
[23:14:26.211] [CLIENTE UDP] [TIMEOUT] Sem ACK para seq=2 apos 1.0s.
[23:14:26.211] [CLIENTE UDP] [RETRANSMISSAO #1] seq=2 -> 'Telemetria no-01: MEM 61% (cenario com perda/retransmissao)' (timeout=1.0s)
[23:14:26.211] [CLIENTE UDP] [CONFIRMACAO RECEBIDA] ACK seq=2 | status=PROCESSADO
------------------------------------------------------------
[23:14:26.211] [CLIENTE UDP] [ENVIO ORIGINAL] seq=3 -> 'Telemetria no-01: DISCO 48%' (timeout=1.0s)
[23:14:26.211] [CLIENTE UDP] [CONFIRMACAO RECEBIDA] ACK seq=3 | status=PROCESSADO
------------------------------------------------------------
```

## 2. Evidências no Servidor UDP (Recepção, Perda Simulada e Envio de ACK)
```text
[23:14:24.705] [SERVIDOR UDP] Escutando em 127.0.0.1:9008...
[23:14:25.210] [SERVIDOR UDP] Recebido seq=1 (tentativa=1) de 127.0.0.1:49781 | payload='Telemetria no-01: CPU 22%'
[23:14:25.210] [SERVIDOR UDP] ACK enviado para seq=1 (PROCESSADO) -> 127.0.0.1:49781
[23:14:25.210] [SERVIDOR UDP] Recebido seq=2 (tentativa=1) de 127.0.0.1:49781 | payload='Telemetria no-01: MEM 61% (cenario com perda/retransmissao)'
[23:14:25.210] [SERVIDOR UDP] SIMULACAO DE PERDA: ignorando seq=2 na 1a tentativa (sem envio de ACK).
[23:14:26.211] [SERVIDOR UDP] Recebido seq=2 (tentativa=2) de 127.0.0.1:49781 | payload='Telemetria no-01: MEM 61% (cenario com perda/retransmissao)'
[23:14:26.211] [SERVIDOR UDP] ACK enviado para seq=2 (PROCESSADO) -> 127.0.0.1:49781
[23:14:26.211] [SERVIDOR UDP] Recebido seq=3 (tentativa=1) de 127.0.0.1:49781 | payload='Telemetria no-01: DISCO 48%'
[23:14:26.211] [SERVIDOR UDP] ACK enviado para seq=3 (PROCESSADO) -> 127.0.0.1:49781
```

## 3. Análise Técnica
Implementei uma camada de confiabilidade sobre UDP utilizando identificadores sequenciais (`seq`), respostas explícitas de confirmação (`ACK`), timeout configurável via `settimeout(1.0)` e limite máximo de 3 retransmissões. Na execução registrada, observei que as mensagens `seq=1` e `seq=3` foram confirmadas imediatamente no primeiro envio. Já na mensagem `seq=2`, o servidor descartou intencionalmente o primeiro datagrama para simular perda na rede; após aguardar 1 segundo sem resposta, o cliente disparou o evento de timeout, realizou a retransmissão com o mesmo `seq=2` e recebeu o `ACK` correspondente, comprovando a recuperação de entrega sobre um protocolo originalmente não confiável.
