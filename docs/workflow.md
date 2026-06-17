# Workflow — Architecture Decision Loop (harness)

Este harness ejecuta el *Architecture Decision Loop* con un **lead orquestador**
(`arch_lead`, el rol que Claude asume siempre aquí) y cuatro subagentes
especializados. El lead **no decide ni redacta** el contenido técnico: coordina,
custodia la disciplina del flujo y mantiene la trazabilidad.

## Principio rector

> Asistente de decisión, **nunca** sustituto del juicio humano.
> Cada fase produce un artefacto. El flujo puede volver atrás.

## Conocimiento reutilizable: el catálogo de servicios

Las APIs/servicios **propios** que el diseño debe usar o que viven en el flujo se
documentan una sola vez en `catalog/` (ver `catalog/README.md` y la plantilla
`docs/service-template.md`). Cada decisión los **referencia** por slug desde
`servicios_propios` en su intake. Así el `analyst` los toma como restricción, el
`architect` hace que las alternativas los respeten (y usa sus límites/SLA como
techo), y el `secretary` los cita en el contexto y el ADR.

## Ciclo de vida de una decisión

```
intake.json (humano)
   │
   ▼
[arch_lead] valida intake → calcula stakes_score → fija modo  (depth-modes.md)
   │
   ▼
   F1 Contexto ─ F2 Doc ─ F3 Alternativas ─ F4 Trade-offs ─ F5 Selección
                                                                │
                            (Scale/Standard) F6 Red Team ◄──────┤
                                  (Scale)     F7 Premortem      │
   ┌──── ¿robustez insuficiente? vuelve a F3/F5 ◄───────────────┘
   │
   ▼
   F8 ADR ─ (Scale) F9 Simulación 10x ─ F10 RFC+rollback ─ F11 Cierre
   │
   ▼
estado: decidido   →   (cambian condiciones) → reabierto → nuevo ciclo
```

Las fases que corren dependen del modo (ver `depth-modes.md §5`).

## Puertas humanas obligatorias

El lead **para y pide intervención humana** en:

1. **Confirmación de modo** — tras calcular el `stakes_score`, antes de arrancar.
2. **Selección de candidata (F5)** — el humano elige entre las alternativas; la IA recomienda, no decide.
3. **Aprobación del ADR (F8)** — el ADR no se marca `decidido` sin visto bueno humano.

## Los agentes (en `.claude/agents/`)

| Agente | Hace | NO hace |
|---|---|---|
| `arch_lead` | coordina fases, calcula modo, custodia puertas, mantiene `progress/` | no propone arquitecturas ni redacta ADR/RFC |
| `analyst` | F1: descubre contexto con preguntas; no propone soluciones | no propone soluciones |
| `architect` | F3/F4/F9: alternativas, matriz, simulación | no cierra la decisión solo |
| `critic` | F6/F7: red team, premortem, simulación de stakeholders | no rediseña; señala puntos ciegos |
| `secretary` | F2/F8/F10: doc de contexto, ADR, RFC, trazabilidad | no opina sobre la decisión |

## Regla anti-teléfono-descompuesto

Cuando el `arch_lead` lanza un subagente, le ordena **escribir el resultado en un
archivo** y devolver solo la referencia (ruta + resumen de 2 líneas), nunca el
contenido completo. Archivos por fase:

```
decisions/<id>/
  intake.json
  contexto.md          (F2, secretary)
  alternativas.md      (F3, architect)
  tradeoffs.md         (F4, architect)
  red-team.md          (F6, critic)
  premortem.md         (F7, critic)
  ADR.md               (F8, secretary)
  simulacion.md        (F9, architect)
  RFC.md               (F10, secretary)
```

Y la bitácora viva en `progress/` (ver `progress/current.md`):
```
progress/
  current.md                      sesión actual (se vacía al cerrar)
  history.md                      bitácora append-only de todas las sesiones
  <id>__F<n>_<fase>.md            log por fase con la discusión y el porqué
```

## Protocolo del lead al recibir una decisión

1. Leer `AGENTS.md` y `progress/current.md`.
2. Leer/crear `decisions/<id>/intake.json`. Si falta info crítica → lanzar `analyst` (F1) o preguntar al humano.
3. Calcular `stakes_score` y modo (`depth-modes.md`). Escribirlo en el intake. **Puerta humana 1.**
4. Ejecutar las fases del modo, una a una, lanzando el subagente que toca y registrando en `progress/`.
5. En F5 y F8: **puertas humanas**.
6. Si el `critic` (F6/F7) marca robustez insuficiente → volver a F3 o F5.
7. Cerrar (F11): estado `decidido`, definir condiciones de reapertura, mover resumen de sesión a `history.md`.

## Iteración y reapertura

Una decisión cerrada se **reabre** cuando se cumple una condición de reapertura
registrada en F11 (p.ej. "si el tráfico supera 50k/día", "si entra un segundo
equipo", "si cambia el proveedor cloud"). Reabrir = nuevo ciclo que **hereda** el
ADR previo como contexto y lo supersede, no lo borra.
