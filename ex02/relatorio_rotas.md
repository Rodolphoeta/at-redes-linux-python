# Exercício 2 — Alteração Controlada de Rotas

## 1. Análise da Tabela de Rotas Inicial
* **Rota default:** `default via 192.168.244.2 dev ens33 proto dhcp src 192.168.244.129 metric 100 `
* **Interface utilizada na rota default:** `ens33`
* **Rotas específicas presentes no sistema:**
```text
172.17.0.0/16 dev docker0 proto kernel scope link src 172.17.0.1 linkdown 
192.168.244.0/24 dev ens33 proto kernel scope link src 192.168.244.129 metric 100 
```

### Evidência: Tabela de Rotas Original (`ip route`)
```text
default via 192.168.244.2 dev ens33 proto dhcp src 192.168.244.129 metric 100 
172.17.0.0/16 dev docker0 proto kernel scope link src 172.17.0.1 linkdown 
192.168.244.0/24 dev ens33 proto kernel scope link src 192.168.244.129 metric 100 
```

## 2. Aplicação da Rota Restrita e Rollback
### Evidência: Tabela Após Adicionar Rota Restrita (`198.51.100.10/32 dev lo`)
```text
default via 192.168.244.2 dev ens33 proto dhcp src 192.168.244.129 metric 100 
172.17.0.0/16 dev docker0 proto kernel scope link src 172.17.0.1 linkdown 
192.168.244.0/24 dev ens33 proto kernel scope link src 192.168.244.129 metric 100 
198.51.100.10 dev lo scope link 
--- Teste de roteamento (ip route get) ---
198.51.100.10 dev lo src 192.168.244.129 uid 1000 
    cache <local> 
```

### Evidência: Tabela Após Remoção / Rollback (`ip route`)
```text
default via 192.168.244.2 dev ens33 proto dhcp src 192.168.244.129 metric 100 
172.17.0.0/16 dev docker0 proto kernel scope link src 172.17.0.1 linkdown 
192.168.244.0/24 dev ens33 proto kernel scope link src 192.168.244.129 metric 100 
```

## 3. Justificativa Técnica e Plano de Rollback
* **Escopo restrito (`/32`):** A rota foi adicionada com máscara `/32` (host único) e apontando para um endereço de documentação (`198.51.100.10`) na interface `lo`. Isso isola o impacto a um único destino de teste, evitando desvio de tráfego real ou perda de conectividade da VM.
* **Rollback planejado:** Como rotas adicionadas via `ip route add` residem apenas na memória volátil do kernel (não persistem após reboot) e o comando exato de reversão (`sudo ip route del 198.51.100.10/32 dev lo`) foi preparado previamente, a remoção restaurou imediatamente a tabela original.
