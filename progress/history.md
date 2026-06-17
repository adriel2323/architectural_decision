# Bitácora histórica (append-only)

> Cada vez que se cierra una sesión, su resumen se añade aquí.
> No edites entradas anteriores. Solo añades al final.

---

## 2026-06-16 — Bootstrap del harness de decisiones arquitectónicas
- **Agente:** humano (Adriel) + Claude
- **Cambios:** estructura del arnés — intake JSON, `docs/` (intake.schema, depth-modes, workflow), `progress/`, esqueleto `.claude/`.
- **Resultado:** base lista. Pendiente: prompts de los 5 agentes y plantillas ADR/RFC/tradeoffs.

## 2026-06-16 — Intake simplificado + segunda tanda completa
- **Agente:** humano (Adriel) + Claude
- **Cambios:** intake reescrito a enums ágiles (incluye `equipo.dedicacion`); `score.py` y `depth-modes.md` propagados; 5 agentes (`arch_lead`, `analyst`, `architect`, `critic`, `secretary`); `CLAUDE.md`, `AGENTS.md`; plantillas ADR/RFC/tradeoff-matrix; `SKILL.md`; ejemplos express y scale.
- **Verificación:** `./init.sh` 26/26 ✓. `score.py`: scale=93.3, express=10.0.
- **Resultado:** harness completo y funcional. Listo para correr la primera decisión real.

## 2026-06-16 — Catálogo de servicios/APIs propios
- **Agente:** humano (Adriel) + Claude
- **Cambios:** `catalog/` (README índice + `payments-core.md` + `specs/`), plantilla `docs/service-template.md`, bloque `servicios_propios.{obligatorios,en_flujo}` en intake/schema, cableado en `analyst`/`architect`/`secretary`, `workflow.md` y `AGENTS.md`. Nuevo validador `tools/check_catalog.py` (slugs → ficha) integrado a `init.sh`.
- **Verificación:** `./init.sh` 33/33 ✓. Validador muerde con slug inexistente (exit 1).
- **Resultado:** las decisiones pueden declarar servicios propios obligatorios/en-flujo con contrato, límites y SLA, y el loop los respeta.
