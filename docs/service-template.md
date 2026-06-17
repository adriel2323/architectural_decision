# Plantilla de ficha de servicio / API propio

> Copiá este formato a `catalog/<slug>.md`. Una ficha por servicio o API propio
> que el equipo opera o debe consumir. El `slug` es el id estable que el intake
> usa para referenciarlo (`servicios_propios.obligatorios` / `en_flujo`).
>
> Manténela **liviana**: campos cortos, y enlazá al contrato real (OpenAPI/proto)
> en vez de copiarlo. Lo que importa acá es lo que **condiciona una decisión de
> arquitectura**: estado, contrato, límites y restricciones.

```markdown
# <Nombre del servicio>  ·  `<slug>`

- **Estado:** estable | beta | deprecado | planificado
- **Dueño:** <equipo / persona>
- **Tipo:** REST | gRPC | GraphQL | eventos | base de datos | batch | otro
- **Propósito:** <1 línea: qué hace>

## Cómo se usa
- **Endpoint / host:** <url base o cómo se accede>
- **Auth:** apiKey | OAuth2 | mTLS | token interno | ninguna
- **Contrato / spec:** <link a OpenAPI/proto, o `catalog/specs/<archivo>`>
- **Docs:** <link>

## Límites y SLA
- **Rate limit:** <p.ej. 100 req/s>
- **Latencia típica / p99:** <p.ej. 40ms / 200ms>
- **Disponibilidad comprometida:** <p.ej. 99.9%>

## Datos y acoplamiento
- **Fuente de verdad de:** <qué datos posee este servicio>
- **Depende de:** <otros servicios/slugs>
- **Consumido por:** <quién lo usa hoy>

## Restricciones / notas para arquitectura
- <lo que condiciona diseños: "solo síncrono", "sin paginación", "en migración a
  v2 en Q3", "no escala más de ~5k req/s", "datos solo en región UE">
```

## Specs crudas

Si tenés el OpenAPI/proto real, dejalo en `catalog/specs/<slug>.yaml|.proto` y
enlazalo desde el campo **Contrato / spec**. El `architect` puede leerlo cuando
necesite el detalle del contrato.
