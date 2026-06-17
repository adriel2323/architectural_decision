# AGENTS.md — Mapa de navegación

> Punto de entrada para cualquier agente que trabaje en este repositorio.
> NO es una biblia de reglas: es un **mapa**. Leé solo lo que necesites cuando lo
> necesites (divulgación progresiva).
>
> Este repo ejecuta el **Architecture Decision Loop**: contexto → alternativas →
> trade-offs → selección → crítica → ADR → simulación → RFC → cierre.
> El detalle del flujo está en `docs/workflow.md`.

---

## 1. Antes de empezar (obligatorio)

1. Ejecutá `./init.sh` y verificá que termina sin errores. Si falla, **pará**.
2. Leé `progress/current.md` para saber en qué quedó la última sesión.
3. Leé `docs/workflow.md` y `docs/depth-modes.md` antes de coordinar nada.
4. Actuás como `arch_lead` (ver `CLAUDE.md`). El contenido lo producen los subagentes.

## 2. El flujo en una línea

```
intake.json → [score] modo → F1..F11 (según modo) → ADR/RFC → decidido → (reapertura)
```
Tres puertas humanas: confirmación de modo, selección de candidata (F5), aprobación del ADR (F8).

## 3. Mapa del repositorio

| Archivo / carpeta | Qué contiene | Cuándo leerlo |
|---|---|---|
| `decision-intake.json` | Plantilla de intake (se copia a `decisions/<id>/intake.json`) | Al abrir una decisión |
| `progress/current.md` | Estado de la sesión actual | Siempre, al empezar |
| `progress/history.md` | Bitácora append-only de sesiones | Si necesitás contexto histórico |
| `docs/workflow.md` | El loop completo, agentes, puertas, fases | Antes de coordinar |
| `docs/depth-modes.md` | Rúbrica del stakes_score y qué fases corre cada modo | Para fijar profundidad |
| `docs/intake.schema.md` | Opciones válidas de cada campo del intake | Al completar el intake |
| `docs/adr-template.md` | Plantilla de ADR (y mini-ADR) | Fase F8 |
| `docs/rfc-template.md` | Plantilla de RFC + rollback | Fase F10 |
| `docs/tradeoff-matrix.md` | Criterios, pesos y escala 1–5 de la matriz | Fase F4 |
| `docs/service-template.md` | Plantilla de ficha de servicio/API propio | Al registrar un servicio |
| `catalog/` | Fichas reutilizables de servicios/APIs propios + índice | Si la decisión usa servicios propios |
| `tools/score.py` | Calcula stakes_score y modo desde un intake | Paso 1 (profundidad) |
| `.claude/agents/` | `arch_lead`, `analyst`, `architect`, `critic`, `secretary` | Si orquestás trabajo |
| `decisions/<id>/` | Artefactos de cada decisión (contexto, alternativas, ADR, RFC…) | Por decisión |

## 4. Las fases (resumen)

| ID | Fase | Agente | Artefacto |
|---|---|---|---|
| F1 | Descubrimiento de contexto | analyst | `progress/<id>__F1_contexto.md` |
| F2 | Documento de contexto | secretary | `contexto.md` |
| F3 | Alternativas | architect | `alternativas.md` |
| F4 | Matriz de trade-offs | architect | `tradeoffs.md` |
| F5 | Selección de candidata | ⏸ humano | (registrada en `progress/`) |
| F6 | Red Team | critic | `red-team.md` |
| F7 | Premortem | critic | `premortem.md` |
| F8 | ADR | secretary | `ADR.md` (⏸ humano aprueba) |
| F9 | Simulación 10x | architect | `simulacion.md` |
| F10 | RFC + rollback | secretary | `RFC.md` |
| F11 | Cierre / reapertura | arch_lead | estado + condiciones |

Qué fases corre cada modo: `docs/depth-modes.md §5`.

## 5. Convenciones

- Una decisión = una carpeta `decisions/AD-NNNN/`.
- Los agentes **escriben a archivos** y devuelven solo referencias (anti-teléfono-descompuesto).
- Los ADR no se borran: se **superseden**.
- Todo desvío del modo se registra en `control_profundidad` del intake.
