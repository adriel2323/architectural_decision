# Modos de profundidad y cálculo del *stakes score*

El sistema corre el mismo loop de decisión arquitectónica en **tres
profundidades**. La idea central: una decisión barata y reversible no merece un
premortem ni una simulación 10x; una decisión irreversible y de misión crítica
no debería resolverse "a ojo". El intake mide cuánto está en juego y el modo
ajusta cuántas fases del loop se ejecutan.

## 1. El cálculo (`stakes_score`, 0–100)

Seis dimensiones, cada una puntuada 0–5, con peso. `score = Σ(valor × peso) / Σ(peso × 5) × 100`.

| Dimensión | Peso | Campo del intake | 0 → 5 |
|---|---|---|---|
| **Reversibilidad** | 3 | `riesgo.reversibilidad` | reversible → irreversible |
| **Coste de error** | 3 | `riesgo.coste_de_error` | bajo → crítico |
| **Escala** | 2 | `escala_esperada` | plano → 10x+ |
| **Horizonte de vida** | 2 | `riesgo.horizonte_vida` | descartable → 3+ años |
| **Acoplamiento organizacional** | 1 | `alcance_organizacional` | un equipo → muchos |
| **Incertidumbre de requisitos** | 1 | `riesgo.incertidumbre` | baja → alta |

Mapeo de enums a valor 0–5:

```
reversibilidad:         reversible=0   costosa=3      irreversible=5
coste_de_error:         bajo=0  medio=2  alto=4        critico=5
escala_esperada:        plano=0  lineal=2  fuerte=4    10x+=5
horizonte_vida:         descartable=0   corto_1_2=3    largo_3+=5
alcance_organizacional: un_equipo=0     pocos_2_3=3    muchos_4+=5
incertidumbre:          baja=0  media=3  alta=5
```

> `equipo.dedicacion` y `urgencia` **no** entran en el score (no cambian lo que
> está en juego). Son modificadores del *plan*: el lead los usa para el chequeo
> de realismo de tiempos y el tie-breaker de §3.

## 2. Umbrales → modo

| stakes_score | modo sugerido |
|---|---|
| **0–34** | `express` |
| **35–64** | `standard` |
| **65–100** | `scale` |

## 3. El tie-breaker del deadline (deuda de decisión)

La presión de tiempo **no baja lo que está en juego**, solo tienta a saltar
fases. Regla:

- Si `ventana_implementacion` es muy corta **y** `stakes_score ≥ 65`: NO se
  degrada a express automáticamente. El `arch_lead` propone un **modo `scale`
  recortado en tiempo** (fases time-boxed) y registra la tensión como riesgo.
- Si el humano fuerza un modo por debajo del sugerido, el `arch_lead` escribe en
  `control_profundidad.justificacion_override` la **deuda de decisión** asumida
  (qué fase se saltó y qué punto ciego queda abierto) y lo lleva al ADR.

## 4. Catálogo de fases

IDs estables (se usan en `fases_forzadas` / `fases_omitidas` y en `progress/`):

| ID | Fase | Agente |
|---|---|---|
| `F1` | Descubrimiento del contexto | analyst |
| `F2` | Documento de contexto | secretary |
| `F3` | Generación de alternativas | architect |
| `F4` | Matriz de trade-offs | architect (+ analyst) |
| `F5` | Selección de candidata | arch_lead + humano |
| `F6` | Red Team / Devil's Advocate | critic |
| `F7` | Premortem | critic |
| `F8` | ADR | secretary |
| `F9` | Simulación evolutiva (10x, equipo, regiones) | architect |
| `F10` | RFC + plan de implementación y rollback | secretary (+ architect) |
| `F11` | Cierre / condiciones de reapertura | arch_lead |

## 5. Qué fases corre cada modo

| Fase | Express | Standard | Scale |
|---|:---:|:---:|:---:|
| F1 Contexto | ligero (5–7 preguntas) | completo | completo + stakeholders |
| F2 Doc contexto | inline en el ADR | sí | sí |
| F3 Alternativas | 2 | 3 | 3–5 |
| F4 Trade-offs | tabla rápida | matriz 1–5 | matriz 1–5 + sensibilidad |
| F5 Selección | sí | sí | sí |
| F6 Red Team | — | ligero | completo |
| F7 Premortem | — | — | completo |
| F8 ADR | mini-ADR | ADR | ADR |
| F9 Simulación 10x | — | opcional | completo |
| F10 RFC + rollback | — | RFC breve | RFC completo |
| F11 Cierre/reapertura | trigger simple | sí | sí + revisión programada |

**Express** = ruta mínima viable: F1→F3→F4→F5→F8. Sale rápido, con un
mini-ADR honesto sobre lo que NO se analizó.
**Standard** = loop equilibrado con crítica ligera y RFC.
**Scale** = loop completo del spec semilla, con premortem, simulación de
stakeholders y evolución a 10x.

## 6. Reglas de override

- `fases_forzadas` añade fases por encima del modo (p.ej. correr `F7` premortem
  en un proyecto `standard` porque tiene un riesgo legal puntual).
- `fases_omitidas` quita fases — **siempre** exige `justificacion_override`.
- El modo nunca es una cárcel: es un punto de partida trazable. Todo desvío
  queda en el JSON y en el ADR.
