# Plantilla de ADR (Architecture Decision Record)

> Copiá este formato a `decisions/<id>/ADR.md`. Un ADR registra **una** decisión
> y su porqué, de forma que alguien dentro de 2 años entienda el contexto sin
> reconstruir la discusión. No se edita el contenido tras aprobarse: se supersede.

```markdown
# AD-NNNN — <título de la decisión>

- **Estado:** propuesto | decidido | revisado | reabierto | superseded by AD-XXXX
- **Fecha:** YYYY-MM-DD
- **Modo:** express | standard | scale   (stakes_score: NN)
- **Decisores:** <humanos que firman>

## Contexto y problema
<Qué problema resuelve, por qué ahora, restricciones y no-negociables relevantes.
Resumen de `contexto.md`.>

## Opciones consideradas
1. **<Opción A>** — <una línea>.
2. **<Opción B>** — <una línea>.
3. **<Opción C>** — <una línea>.

(Matriz completa en `tradeoffs.md`.)

| Criterio (peso) | A | B | C |
|---|:--:|:--:|:--:|
| ... | | | |
| **Ponderado** | | | |

## Decisión
<Opción elegida por el humano en F5 y la justificación: por qué esta y no las otras.>

## Consecuencias
- **Positivas:** ...
- **Negativas / trade-offs aceptados:** ...
- **Riesgos vivos** (del red team / premortem que se aceptan, no se mitigan ahora): ...

## Deuda de decisión
<Solo si el modo se recortó por urgencia u override: qué fase se saltó y qué punto
ciego queda abierto. Si no hubo, escribir "ninguna".>

## Condiciones de reapertura
<Umbrales que, si se cumplen, abren un nuevo ciclo: p.ej. "tráfico > 50k/día",
"entra un 2º equipo", "cambia el proveedor cloud".>

## Referencias
- contexto.md · alternativas.md · tradeoffs.md · red-team.md · premortem.md
```

---

## Variante mini-ADR (modo express)

Para decisiones de bajo riesgo. Cabe en una pantalla.

```markdown
# AD-NNNN — <título>   ·   express   ·   YYYY-MM-DD

**Contexto:** <2–3 líneas.>
**Decisión:** <qué se eligió.>
**Alternativas descartadas:** <A — por qué no> · <B — por qué no>
**Consecuencias:** <lo bueno y lo que aceptamos como costo.>
**Qué NO se analizó:** <honestidad sobre las fases que se saltaron.>
**Se reabre si:** <condición simple.>
```
