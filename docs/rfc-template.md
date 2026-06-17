# Plantilla de RFC + plan de implementación

> Fase **F10**. El RFC traduce la decisión del ADR en un **plan accionable** y su
> **plan de rollback**. Lo arma el `secretary` con apoyo del `architect`.
> En express normalmente se omite; en standard va una versión breve.

```markdown
# RFC AD-NNNN — <título>

- **Estado:** borrador | en revisión | aprobado
- **Fecha:** YYYY-MM-DD
- **Decisión de referencia:** decisions/AD-NNNN/ADR.md

## 1. Problema
<Qué resolvemos y para quién. 1 párrafo.>

## 2. Propuesta
<La solución elegida, descrita lo bastante concreta para construirla. Diagrama
si ayuda. Componentes, datos, integraciones.>

## 3. Alternativas consideradas
<1 línea por alternativa descartada y por qué. Remite a tradeoffs.md.>

## 4. Impacto
- **Equipos afectados:** ...
- **Sistemas / integraciones tocadas:** ...
- **Coste estimado:** CAPEX inicial + OPEX mensual.
- **Riesgos y mitigaciones:** (resumen de red-team.md / premortem.md).

## 5. Plan de implementación (por fases)
| Fase | Entregable | Responsable | Criterio de "hecho" |
|---|---|---|---|
| 0 | <preparación / spike> | | |
| 1 | <MVP de la decisión> | | |
| 2 | <...> | | |

> Si el modo es **scale time-boxed** (recorte por urgencia), marcá aquí qué se
> entrega en la ventana y qué queda como fast-follow.

## 6. Plan de rollback
- **Disparadores de aborto:** <qué señales nos hacen revertir>.
- **Cómo se revierte:** <pasos concretos; feature flags, datos, dependencias>.
- **Punto de no retorno:** <a partir de qué momento revertir ya no es barato>.
- **Plan B:** <la siguiente mejor opción de la matriz, por si esta falla>.

## 7. Evolución (solo scale)
<Resumen de simulacion.md: qué aguanta a 10x, qué cede primero, qué decisión de
hoy revisar. Conecta con las condiciones de reapertura del ADR.>

## 8. Validación
<Definición de hecho de la decisión: KPIs/SLAs que confirman que funcionó.>
```
