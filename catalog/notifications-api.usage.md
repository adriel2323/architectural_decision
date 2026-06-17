# Guía de uso — API de Notificaciones (envío de WhatsApp)

> Guía práctica para **enviar mensajes de WhatsApp** con la API de Notificaciones
> de la Municipalidad de San Nicolás. Fuente: OpenAPI 3.1 en
> `catalog/specs/notifications-api.openapi.es.json` · docs:
> <https://notifications.muni-sn.com.ar/docs/spanish>.
> La API también hace email (SMTP) y Telegram; acá cubrimos WhatsApp.

## Lo esencial

- **Base URL:** `https://notifications.muni-sn.com.ar` (los paths de abajo son relativos).
- **Auth:** API key en header `apikey: <key>` **o** `Authorization: Bearer <key>`.
  - **Service key** (`sk_…`): acotada a tu sistema; ve y envía solo lo suyo. **Es la que usás para enviar.**
  - **Admin master key:** comodín; necesaria solo para CRUD de servicios, `*/sync`, plantillas en vivo y asignación de plantillas.
- **Formato:** todo en **snake_case**. Las **claves desconocidas se rechazan con `400`** (cuidado con camelCase).
- **Teléfonos:** solo dígitos, con código de país, **sin `+`**. Celular AR en WhatsApp lleva el `9`: `549` + área + número → `5493364496756`.
- **Solo plantillas aprobadas:** WhatsApp no permite texto libre. Solo podés enviar una plantilla en estado `APPROVED`.

## Modelo mental del envío

```
(1) Plantilla APPROVED  ──>  (2) POST /notifications/send  ──>  202 (queued/submitted)
                                                                      │
                              estado final (async) ◄─── webhook Gupshup  /  GET /notifications/{id}
```

El envío es **asíncrono**: el `202` confirma que se encoló y se mandó a Gupshup,
no que se entregó. El estado final llega por webhook (`POST /webhooks/gupshup`) o
lo consultás vos.

## 1. Tener la plantilla aprobada

- Una plantilla se crea con `POST /templates` y queda `PENDING`; consultá
  `POST /templates/{id}/sync` hasta que pase a `APPROVED` (lo aprueba Meta/Gupshup,
  fuera de tu control).
- Para enviar, identificá la plantilla por **`template_id`** (preferido) **o** por
  **`name`** (+ `language` si el nombre existe en varios idiomas).

## 2. Enviar — `POST /notifications/send`

Se crea **una fila por destinatario**; la respuesta resume `submitted` / `failed`.

### Slots de variables (separados, no se mezclan)
| Campo | Para qué |
|---|---|
| `header_params` | valores `{{n}}` de un header TEXT (`[]` si no aplica) |
| `body_params` | valores `{{n}}` del BODY, en orden |
| `button_params` | valores `{{n}}` de **botones URL dinámicos**, en orden |
| `message` | media (image/video/document) por URL para headers de media |
| `wait_ms` | bloquea hasta N ms (≤ 15000) para ver un resultado async inline |

### Ejemplo mínimo (por nombre)
```bash
curl -X POST https://notifications.muni-sn.com.ar/notifications/send \
  -H "apikey: sk_xxx" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "turnos_recordatorio",
    "language": "es_AR",
    "to": "5493364496756",
    "body_params": ["Juan", "12/05", "10:30"]
  }'
```

### Envío masivo (mismo template, varios destinos)
```json
{ "template_id": "5f60b5d4-2d4e-4d9d-9f4e-2a3f7c4f1b22",
  "to": ["5493364496756", "5491198765432"],
  "body_params": ["Juan", "12/05", "10:30"] }
```

### Header con imagen por URL
```json
{ "template_id": "…", "to": "5493364496756", "body_params": ["vecino"],
  "message": { "type": "image", "image": { "link": "https://example.com/map.jpg" } } }
```

### Botón URL dinámico
```json
{ "template_id": "…", "to": "5493364496756", "body_params": ["Juan"], "button_params": ["?ref=abc"] }
```

### Esperar el resultado inline (p. ej. frequency cap)
```json
{ "template_id": "…", "to": "5493364496756", "body_params": ["Juan"], "wait_ms": 8000 }
```

> Para subir un archivo en vez de URL, usá `multipart/form-data`: campo `payload`
> con el JSON (como string) + campo `file` con el binario (excluyente con `message`).

### Respuesta `202`
```json
{
  "status": "success",
  "template": { "id": "…", "element_name": "turnos_recordatorio", "status": "APPROVED" },
  "total": 2, "submitted": 2, "failed": 0,
  "results": [
    { "notification_id": "uuid", "destination": "5493364496756",
      "status": "submitted", "message_id": "gupshup-id", "error": null, "error_code": null }
  ]
}
```
Cada `result`: `notification_id`, `destination`, `status`, `message_id`, `error`, `error_code`.

## 3. Estado y ciclo de vida

`GET /notifications/{id}` → estado actual + **rastro de eventos** (envíos, callbacks, reintentos, errores).

Ciclo de vida (`NotificationStatus`):
```
queued → submitted → sent → delivered → read
                         └────────────→ failed
```
- `queued`: fila insertada. `submitted`: Gupshup aceptó. `sent`: WhatsApp despachó.
  `delivered`: llegó al dispositivo. `read`: lo leyó. `failed`: ver `error` / `error_code`.
- `error_code` en fallas: status HTTP de un rechazo síncrono de Gupshup, o código de
  Meta para fallas async (p. ej. `130472` = frequency cap).

`GET /notifications` lista con filtros; **`POST /notifications/{id}/retry`** reenvía una
fallida reutilizando plantilla, destino y params (otro estado → `400`).

## 4. Recibir el estado final — webhook

Gupshup llama a `POST /webhooks/gupshup` con la entrega / estado de plantilla.
Es público (protegido por token interno). Si querés enterarte del `delivered`/`read`
sin pollear, asegurate de que ese webhook esté configurado del lado del servicio.

## Errores comunes

| Código | Causa típica |
|---|---|
| `400` | clave desconocida (camelCase), params que no matchean la plantilla, retry sobre algo no-`failed` |
| `401` | falta o es inválida la API key |
| `403` | la service key no tiene alcance sobre esa plantilla/servicio |
| `404` | plantilla / notificación inexistente |
| `502` | error aguas arriba con Gupshup |

## Notas / pendientes a confirmar con el equipo dueño

- **Rate limits:** el spec **no** los documenta. Confirmar límites de envío/segundo y de lote.
- **SLA / disponibilidad:** no comprometidos en el spec.
- **Base URL exacta** por entorno (el server del spec es `{baseUrl}` variable).
- WhatsApp impone la **ventana de 24h** y políticas de Meta sobre plantillas (categorías, frequency cap).
