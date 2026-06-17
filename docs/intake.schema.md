# Esquema del Intake — opciones para elegir

El intake es **ágil a propósito**: casi todo se completa eligiendo una opción de
una lista. Solo `objetivo` y las 3 listas finales son texto libre (y esas son
opcionales). El **detalle fino** (requerimientos funcionales, KPIs, SLAs,
presupuesto, integraciones exactas) **no va en el intake**: lo descubre el
`analyst` en la fase **F1**. El intake solo sirve para enmarcar y elegir la
profundidad del análisis.

## `meta`
| Campo | Opciones / formato |
|---|---|
| `decision_id` | `AD-NNNN`. Una decisión = una carpeta en `decisions/`. |
| `titulo` | texto corto. |
| `fecha` | `YYYY-MM-DD`. |
| `autor` | texto. |
| `estado` | `intake` → `en_discusion` → `decidido` → `revisado` → `reabierto`. |

## `objetivo`
Texto libre, 1–2 líneas. Qué problema resuelve esta decisión.

## `tipo_proyecto`
| Opción | Significa |
|---|---|
| `greenfield` | algo nuevo, desde cero |
| `evolucion` | crecer/extender algo existente |
| `migracion` | mover/reemplazar tecnología o plataforma |
| `refactor` | reordenar sin cambiar comportamiento |
| `spike` | prueba/exploración corta |

## `equipo`
| Campo | Opciones |
|---|---|
| `tamano` | `solo` (1) · `chico_2_4` (2–4) · `grande_5+` (5 o más) |
| `experiencia` | `junior` · `mixto` · `senior` |
| `dedicacion` | ver tabla abajo |

**`dedicacion`** — dinámica real de trabajo del equipo:
| Opción | Significa |
|---|---|
| `dedicado` | foco casi total en este proyecto |
| `compartido` | reparte tiempo con otros proyectos, pero con bloques estables |
| `fragmentado` | varios proyectos a la vez; rara vez foco sostenido en uno |
| `a_demanda` | solo entra cuando hay urgencias / apaga incendios |

> `dedicacion` **no** cambia la profundidad del análisis (eso lo decide lo que
> está en juego), pero el `arch_lead` la usa como **chequeo de realismo del
> plan**: poca dedicación + alto riesgo = bandera roja sobre los tiempos.

## `escala_esperada`
| Opción | Significa | (valor de score) |
|---|---|---|
| `plano` | uso estable, sin metas de crecimiento | 0 |
| `lineal` | crece de forma predecible | 2 |
| `fuerte` | crecimiento agresivo o picos grandes | 4 |
| `10x+` | esperamos multiplicar por ~10 o más en 12 meses | 5 |

## `urgencia`
| Opción | Significa |
|---|---|
| `sin_fecha` | no hay deadline real |
| `holgado` | hay fecha pero con margen |
| `ajustado` | el tiempo aprieta |
| `para_ayer` | deadline duro e inminente |

> `urgencia` tampoco baja la profundidad: dispara el **tie-breaker de deuda de
> decisión** (ver `depth-modes.md §3`).

## `alcance_organizacional`
| Opción | Significa | (valor de score) |
|---|---|---|
| `un_equipo` | lo decide y opera un solo equipo | 0 |
| `pocos_2_3` | toca 2–3 equipos | 3 |
| `muchos_4+` | 4 equipos o más / decisión transversal | 5 |

## `riesgo` (el bloque que más mueve la profundidad)
| Campo | Opciones | (valores de score) |
|---|---|---|
| `reversibilidad` | `reversible` (two-way door) · `costosa` · `irreversible` (one-way door) | 0 / 3 / 5 |
| `coste_de_error` | `bajo` · `medio` · `alto` · `critico` | 0 / 2 / 4 / 5 |
| `horizonte_vida` | `descartable` · `corto_1_2` (1–2 años) · `largo_3+` (3+ años) | 0 / 3 / 5 |
| `incertidumbre` | `baja` · `media` · `alta` (claridad de los requisitos) | 0 / 3 / 5 |

## `servicios_propios` (referencias al catálogo)
APIs/servicios **propios** ya documentados en `catalog/`. Se referencian por su
`slug` (= nombre del archivo `catalog/<slug>.md`), no por texto libre.

| Campo | Para qué |
|---|---|
| `obligatorios` | slugs de servicios que el diseño **debe** usar (restricción dura). |
| `en_flujo` | slugs de servicios presentes en el flujo; evaluar si se tocan. |

Ejemplo: `"obligatorios": ["payments-core", "auth-sso"]`.

> Si un servicio del flujo aún no tiene ficha en `catalog/`, registralo con
> `docs/service-template.md` antes (o pedíselo al `analyst` en F1). Los terceros
> externos (Stripe, etc.) NO van acá: van en `integraciones`.

## Listas opcionales (texto libre)
| Campo | Para qué |
|---|---|
| `restricciones` | techs/infra obligatorias conocidas de antemano ("AWS", "on-prem"). |
| `integraciones` | sistemas/terceros **externos** con los que sí o sí hay que hablar. |
| `no_negociables` | límites duros ("datos en la UE", "sin tarjetas en nuestros servidores"). |

> Si no las sabés todavía, dejalas vacías: el `analyst` las completará en F1.

## `control_profundidad`
| Campo | Opciones / quién lo llena |
|---|---|
| `modo` | `auto` (calcula el lead) · `express` · `standard` · `scale` (forzado por vos). |
| `modo_calculado` | lo escribe el `arch_lead` tras correr `tools/score.py`. |
| `stakes_score` | 0–100 (ver `depth-modes.md`). |
| `desglose_score` | puntaje por dimensión, para trazabilidad. |
| `fases_forzadas` | IDs de fase a ejecutar aunque el modo no las incluya. |
| `fases_omitidas` | IDs de fase a saltar (exige `justificacion_override`). |
| `justificacion_override` | por qué se desvió del modo calculado. |
