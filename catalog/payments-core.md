# Servicio de pagos interno  ·  `payments-core`

- **Estado:** estable
- **Dueño:** equipo Plataforma / Pagos
- **Tipo:** REST
- **Propósito:** procesa cobros, reembolsos y conciliación contra el proveedor externo.

## Cómo se usa
- **Endpoint / host:** `https://payments.internal/api/v1`
- **Auth:** mTLS + token interno de servicio
- **Contrato / spec:** `catalog/specs/payments-core.yaml` (OpenAPI 3.0)
- **Docs:** wiki interna /plataforma/pagos

## Límites y SLA
- **Rate limit:** 200 req/s por cliente
- **Latencia típica / p99:** 60ms / 350ms
- **Disponibilidad comprometida:** 99.9%

## Datos y acoplamiento
- **Fuente de verdad de:** transacciones, estados de pago, conciliación
- **Depende de:** proveedor externo (Stripe), `ledger-core`
- **Consumido por:** checkout web, app móvil, backoffice

## Restricciones / notas para arquitectura
- Solo síncrono: no expone eventos/webhooks propios (hay que pollear estados).
- No maneja splits a múltiples vendedores: eso queda del lado del consumidor.
- Migración a v2 (con eventos) tentativa para fin de año — no comprometida.
