# Matriz de trade-offs — criterios, pesos y escala

> Guía para la fase **F4**. La matriz hace visible *por qué* una opción gana, no
> solo *que* gana. La construye el `architect`.

## Escala

Cada criterio se puntúa **1–5**, donde **5 = mejor para ese criterio**. Ojo con
los criterios "inversos" (complejidad, riesgo, coste): se puntúan ya invertidos,
de modo que más alto siempre es mejor. Ej.: complejidad baja → 5, complejidad
alta → 1.

## Criterios base

| Criterio | 1 (peor) | 5 (mejor) |
|---|---|---|
| **Simplicidad** (complejidad inversa) | muy compleja de construir/operar | simple, poco que mantener |
| **Coste** | caro (CAPEX/OPEX) | barato |
| **Escalabilidad** | techo cercano | escala sin rediseño |
| **Time-to-market** | lento de entregar | rápido de entregar |
| **Bajo riesgo** (riesgo inverso) | muchos riesgos / lock-in | maduro, reversible |
| **Encaje con el equipo** | el equipo no lo domina | el equipo ya lo sabe |

Podés agregar criterios específicos del caso (p.ej. "compliance", "latencia
multi-región"), pero mantené el set chico: 5–7 criterios.

## Pesos (ajustar al intake)

Los pesos suman 100% y **se derivan del intake**, no se ponen por costumbre:

| Señal del intake | Sube el peso de |
|---|---|
| `urgencia` = `ajustado`/`para_ayer` | Time-to-market |
| `escala_esperada` = `fuerte`/`10x+` | Escalabilidad |
| `coste_de_error` = `alto`/`critico` | Bajo riesgo |
| `presupuesto` ajustado (de F1) | Coste |
| `equipo.experiencia` = `junior` o `dedicacion` baja | Simplicidad, Encaje con el equipo |
| `horizonte_vida` = `largo_3+` | Escalabilidad, Bajo riesgo |

Dejá registrados los pesos elegidos y **por qué** (trazabilidad).

## Formato de `tradeoffs.md`

```markdown
# F4 — Matriz de trade-offs · <titulo>

## Pesos (y por qué)
| Criterio | Peso | Justificación (señal del intake) |
|---|--:|---|
| ... | | |

## Matriz (1–5, mayor = mejor)
| Criterio (peso) | Opción A | Opción B | Opción C |
|---|:--:|:--:|:--:|
| Simplicidad (xx%) | | | |
| ... | | | |
| **Ponderado** | | | |

## Trade-off dominante de cada opción
- A: <una frase>
- B: <una frase>
- C: <una frase>

## Análisis de sensibilidad (solo scale)
<¿El ranking cambia si movés los pesos ±10%? ¿Alguna opción gana solo con pesos
muy particulares? Decilo.>

## Recomendación (no vinculante; decide el humano en F5)
<Cuál y por qué, con su principal debilidad declarada.>
```
