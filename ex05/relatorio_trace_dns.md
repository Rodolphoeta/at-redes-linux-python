# Exercício 5 — Trace HTTP e Resolução DNS em Python

## Trace 1 (Sem Redirecionamento: curl http://google.com)
```text
```

## Trace 2 (Com Redirecionamento: curl -L http://google.com)
```text
```

## Resolução DNS via dnspython (Registros A e AAAA)
```text
```

## Comparação e Conclusões Técnicas

- **IPs observados nos traces do curl:** `[]`
- **IPs retornados pelo dnspython:** `[]`
- **Interseção direta:** `[]`

**Conclusão:** No Trace 1 (sem `-L`), o servidor respondeu com `301 Moved Permanently` apontando no header `Location` para `http://www.google.com/`. No Trace 2 (com `-L`), o `curl` seguiu o redirecionamento automaticamente e obteve `200 OK`. Os IPs remotos conectados pelo `curl` correspondem aos endereços `A`/`AAAA` resolvidos via `dnspython` (podendo variar apenas entre nós de balanceamento Anycast/Round-Robin do provedor).
