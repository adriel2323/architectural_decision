# Discusión: Spec técnico como input de primera clase al Architecture Decision Loop

**Fecha propuesta:** próxima sesión  
**Contexto disparador:** `modulo_vacunas_especificaciones_tecnicas.md`  
**Tipo:** mejora de workflow — no abre un loop, modifica cómo arranca uno

---

## Problema

Cuando llega un spec técnico ya redactado (como el de vacunas), el loop arranca de cero igual: el `analyst` descubre en F1 lo que el spec ya dice, y el `secretary` redacta en F2 lo que el spec ya tiene. Trabajo duplicado. Además, las integraciones declaradas en el spec no se cruzan automáticamente con el catálogo de servicios.

---

## Propuesta: F0 — Pre-procesamiento de spec

Tres cambios concretos al workflow:

### 1. Campo `spec_origen` en `decision-intake.json`

```json
"spec_origen": "catalog/specs/<modulo>.md"
```

El spec se copia a `catalog/specs/` y se ancla desde el intake. Todos los subagentes lo leen como contexto dado.

### 2. Tarea F0 (antes de F1)

El `arch_lead` corre una tarea corta que lee el spec y pre-llena el intake con lo que ya está declarado:

| Campo intake | Fuente en el spec |
|---|---|
| `objetivo` | Situación actual + alcance MVP |
| `restricciones` | Stack, infra existente, constraints de datos |
| `integraciones` | Integraciones externas declaradas |
| `no_negociables` | Invariantes explícitos (p.ej. `quantity >= 0`, atomicidad) |
| `servicios_propios` | Integraciones que matcheen slugs del catálogo |

Lo que F0 **no puede completar** (F1 lo pregunta igual): `equipo`, `escala_esperada`, `urgencia`, `reversibilidad`, `horizonte_vida`.

### 3. F1 como "discovery de delta"

El `analyst` recibe el intake pre-llenado + el spec. Solo pregunta por los campos vacíos y valida los pre-llenados. Pasa de descubrimiento abierto a validación + gap-fill.

---

## Catálogo: dos reglas derivadas

1. **Match automático:** F0 identifica qué integraciones del spec tienen ficha en `catalog/` y las declara en `servicios_propios`.
2. **Ficha pendiente como bloqueo:** si una integración del spec no tiene ficha (ej. `api-provincia` en el spec de vacunas), F0 la registra como pendiente y el `architect` no puede incluirla en alternativas hasta que se documente (mínimo: SLA y rate limit).

---

## Ejemplo concreto — spec de vacunas

| Campo intake | Pre-llenado desde el spec |
|---|---|
| `restricciones` | PostgreSQL existente, NestJS, React, transacciones ACID |
| `integraciones` | API Provincia (saliente), Padrón local, NOMIVAC (futuro) |
| `no_negociables` | Operación egreso atómica, stock nunca negativo en DB |
| `servicios_propios.obligatorios` | `ciudadanos-api` (ficha existe) |
| `servicios_propios.en_flujo` | `api-provincia` (**ficha pendiente → crear antes de F3**) |

---

## Preguntas para la sesión

1. ¿El spec se trata como **propuesta validable** (el analyst puede refutarlo) o como **ground truth** (lo que dice, va)?
2. ¿F0 es una instrucción en `docs/workflow.md` o un script en `tools/`?
3. ¿El campo `spec_origen` va en el intake raíz (`decision-intake.json`) o solo en el intake de cada decisión?
4. ¿Qué mínimo debe tener un spec para que F0 lo procese? (evitar que entre cualquier doc como spec)

---

## Artefactos a producir si se aprueba

- [ ] Campo `spec_origen` en `decision-intake.json`
- [ ] Instrucción de F0 en `docs/workflow.md`
- [ ] Criterio de "spec válido" en `docs/intake.schema.md`
- [ ] `catalog/api-provincia.md` (ficha mínima, como caso de prueba del mecanismo)
- [ ] Actualización de `catalog/README.md` con la nueva convención de `catalog/specs/`
