# Catálogo de servicios / APIs propios

> Conocimiento **reutilizable a nivel repo**: las fichas de los servicios y APIs
> propios que el equipo opera o debe consumir. No es por decisión — el mismo
> servicio aparece en muchas decisiones. Una decisión **referencia** las fichas
> que tiene en juego desde su `intake.json`.

## Cómo se usa

1. **Registrar un servicio:** copiá `docs/service-template.md` a
   `catalog/<slug>.md` y completalo. Si tenés el OpenAPI/proto, dejalo en
   `catalog/specs/` y enlazalo.
2. **Declararlo en una decisión:** en el intake, agregá su `slug` a
   `servicios_propios.obligatorios` (hay que usarlo) o `servicios_propios.en_flujo`
   (está en el flujo, evaluar si se toca).
3. **El loop lo consume:**
   - el `analyst` (F1) trata los **obligatorios** como restricciones duras y
     pregunta por servicios del flujo que aún no estén catalogados;
   - el `architect` (F3/F4) hace que **toda alternativa** integre los obligatorios,
     marca si alguna los reemplaza/bypassea, y usa sus **límites/SLA** como techo
     en la matriz de trade-offs (p.ej. un rate limit que limita la escalabilidad);
   - el `secretary` los cita en `contexto.md` y el ADR.

## Índice

| slug | servicio | estado | tipo |
|---|---|---|---|
| `payments-core` | Servicio de pagos interno | estable | REST |
| `notifications-api` | API de Notificaciones (WhatsApp/Email/Telegram) | estable | REST |
| `ciudadanos-api` | API de Ciudadanos v2 (padrón municipal) | en migración (v1→v2) | REST |

> Fichas con guía de uso extendida enlazan un `<slug>.usage.md` y/o un spec en
> `catalog/specs/`. Ej.: `notifications-api` → `notifications-api.usage.md` +
> `specs/notifications-api.openapi.es.json`.

> Mantené esta tabla al día al agregar fichas. El `slug` debe coincidir con el
> nombre del archivo (`catalog/<slug>.md`).

## Convención de slugs

- minúsculas, kebab-case, estable en el tiempo (`payments-core`, `auth-sso`).
- No lo renombres a la ligera: los intakes lo referencian.
