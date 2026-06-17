# API de Notificaciones  ·  `notifications-api`

- **Estado:** estable (OpenAPI v1.0.0)
- **Dueño:** Municipalidad de San Nicolás — plataforma de notificaciones _(confirmar equipo/contacto)_
- **Tipo:** REST
- **Propósito:** envía notificaciones de **WhatsApp** (vía Gupshup), **email** (SMTP) y **Telegram**, con alcance por servicio y auditoría completa por mensaje.

## Cómo se usa
- **Endpoint / host:** `https://notifications.muni-sn.com.ar`
- **Auth:** API key en header `apikey: <key>` o `Authorization: Bearer <key>`. Dos tipos: **service key** (`sk_…`, acotada a un sistema — la de envío) y **admin master key** (CRUD de servicios, sync, asignación de plantillas).
- **Contrato / spec:** `catalog/specs/notifications-api.openapi.es.json` (OpenAPI 3.1)
- **Guía de uso (WhatsApp):** `catalog/notifications-api.usage.md`
- **Docs:** <https://notifications.muni-sn.com.ar/docs/spanish>

## Límites y SLA
- **Rate limit:** _no documentado en el spec — confirmar con el dueño._
- **Latencia típica / p99:** _no comprometida en el spec._
- **Disponibilidad comprometida:** _no comprometida en el spec._ Sondas: `GET /health`, `GET /health/ready`.
- `wait_ms` por envío: máximo **15000 ms**.

## Datos y acoplamiento
- **Fuente de verdad de:** notificaciones y su rastro de eventos, plantillas (WhatsApp/email/Telegram), suscriptores de Telegram.
- **Depende de:** Gupshup (WhatsApp/Meta), SMTP (email), Telegram Bot API.
- **Consumido por:** sistemas municipales, cada uno con su **service key** (alcance acotado).

## Restricciones / notas para arquitectura
- **WhatsApp = solo plantillas aprobadas.** No hay texto libre; la plantilla debe estar `APPROVED` (la aprueba Meta/Gupshup: `PENDING → APPROVED`, latencia fuera de tu control). Planificá el alta de plantillas con antelación.
- **Envío asíncrono.** `POST /notifications/send` responde `202` (encolado); el estado final (`sent`/`delivered`/`read`/`failed`) llega por **webhook** (`POST /webhooks/gupshup`) o se consulta con `GET /notifications/{id}`. Quien integre necesita webhook o polling, no asumir entrega en la respuesta.
- **Teléfonos AR de WhatsApp** en forma `549` + área + número (con el `9`), solo dígitos sin `+`.
- **snake_case estricto**: las claves desconocidas se rechazan con `400`.
- **Una fila por destinatario** en envíos masivos; la respuesta resume `submitted`/`failed` con `error_code` por destino (p. ej. `130472` = frequency cap de Meta).
- Sujeta a políticas de Meta: **ventana de 24h**, categorías de plantilla y frequency caps.
- Telegram requiere **opt-in** del vecino (no aplica a WhatsApp, pero condiciona si se usa ese canal).
