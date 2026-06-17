---
name: arch-decision
description: >
  Ejecuta el Architecture Decision Loop para una decisión de arquitectura,
  flujo, proceso o tecnología en un proyecto nuevo. Activala cuando haya que
  decidir "cómo construimos esto", elegir entre alternativas técnicas, o cuando
  el trabajo diga "abrí una decisión", "qué arquitectura usamos", "armemos el
  ADR", "evaluemos opciones" o similar. Calcula la profundidad (express /
  standard / scale) desde un intake y coordina las fases con subagentes.
---

# Arch Decision Loop

> Asistente de decisión, nunca sustituto del juicio humano. Una decisión = una
> carpeta en `decisions/AD-NNNN/`. El detalle vive en `docs/workflow.md`.

## Cuándo se usa

Para encarar una decisión arquitectónica de forma trazable e iterable: del
descubrimiento de contexto al ADR/RFC, pasando por alternativas, trade-offs,
crítica y simulación, con la profundidad ajustada a lo que está en juego.

## Pasos

1. **Abrí la decisión.** Asigná `AD-NNNN`, creá `decisions/AD-NNNN/` y copiá
   `decision-intake.json` a `decisions/AD-NNNN/intake.json`.
2. **Completá el intake** (≈5 min, casi todo elegir de listas — ver
   `docs/intake.schema.md`). Lo que no sepas, lo saca el `analyst` en F1.
3. **Calculá la profundidad:** `python3 tools/score.py decisions/AD-NNNN/intake.json`.
   Escribí `stakes_score` / `modo_calculado` en el intake. **⏸ Confirmá el modo con el humano.**
4. **Corré las fases del modo** (ver `docs/depth-modes.md §5`), coordinando como
   `arch_lead` y lanzando subagentes (`analyst`, `architect`, `critic`, `secretary`).
   Cada uno escribe su artefacto en `decisions/AD-NNNN/`.
5. **Puertas humanas:** selección de candidata (F5) y aprobación del ADR (F8).
6. **Cerrá** (F11): estado `decidido`, condiciones de reapertura, y mové el
   resumen de sesión a `progress/history.md`.

## Atajos por modo

- **express** — decisión barata y reversible: F1 ligero → F3 (2 opciones) → F4 →
  F5 → mini-ADR. Sale en una sesión corta.
- **standard** — loop equilibrado con red team ligero y RFC breve.
- **scale** — loop completo: premortem, simulación de stakeholders, evolución 10x,
  RFC con rollback.

## Reglas

- El modo es punto de partida, no cárcel: desviarse se registra en
  `control_profundidad` (`fases_forzadas` / `fases_omitidas` + justificación).
- La urgencia no degrada el modo: dispara el tie-breaker de deuda de decisión.
- Anti-teléfono-descompuesto: los subagentes escriben a archivos y devuelven solo referencias.
