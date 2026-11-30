# Módulo Stock de Vacunas — Spec SDD

> **Propósito:** Spec de trabajo para iterar con IA en flujo SDD. Las `❓` son preguntas abiertas que bloquean decisiones de implementación. Las `⚠️` son decisiones pendientes que afectan arquitectura.

---

## 0. Contexto del sistema

Este módulo es un subsistema del **Sistema de Notificaciones de Vacunación (NOMIVAC)** municipal. El sistema de notificaciones puede determinar a qué ciudadano le corresponde una dosis pero carece de información sobre disponibilidad real en los centros. Este módulo cierra esa brecha.

**Sistemas relacionados:**
- API de Provincia — recibe cargas de aplicación de dosis
- Padrón local — PostgreSQL, búsqueda por DNI
- Sistema de notificaciones NOMIVAC (Airflow ETL + Gupshup)
- `health.dim_vaccines` — catálogo de vacunas **ya existente** (ver sección 5)

---

## 1. Problema

| Situación actual | Impacto |
|---|---|
| No existe registro de stock por centro de salud | No se sabe si hay dosis disponibles antes de notificar al ciudadano |
| Control de stock manual o inexistente | Riesgo de notificar ciudadanos cuando el centro no tiene dosis |
| Carga a API Provincia es proceso separado del stock | No hay descuento automático al registrar una aplicación |

---

## 2. Alcance MVP

### ✅ Incluido
- Ingreso de stock por centro y vacuna (sin trazabilidad de lotes ni vencimientos)
- Registro de aplicación de dosis: descuento de stock + envío a API Provincia en una operación
- Consulta de stock disponible por centro / todas las sedes
- Búsqueda de ciudadano por DNI contra padrón local; fallback carga manual
- Autenticación por usuario, acceso web desde cualquier dispositivo

### ❌ Fuera de alcance v1
- Trazabilidad de lotes / FIFO por vencimiento
- Alertas automáticas por stock bajo
- Integración con NOMIVAC para bloquear notificaciones sin stock
- App móvil nativa

---

## 3. Actores y roles

| Rol | Acciones |
|---|---|
| **Operador de centro** | Ingresar stock, registrar aplicación, consultar stock de su centro |
| **Coordinador municipal** | Consultar stock de todos los centros |
| **Sistema (interno)** | Leer disponibilidad desde NOMIVAC (futuro) |

❓ ¿Existe un sistema de usuarios corporativo ya implementado o se crea desde cero?
❓ ¿El coordinador necesita acceso de escritura o solo lectura?

---

## 4. Flujos principales

### 4.1 Ingreso de stock

```
Operador abre "Ingreso de stock"
  → Selecciona centro de salud (desplegable)
  → Selecciona vacuna (desplegable desde health.dim_vaccines → name)
  → Ingresa cantidad de dosis
  → Confirma
      → Sistema hace UPDATE vaccine_stock SET quantity = quantity + N
      → Registra movimiento: tipo=INGRESO, cantidad, usuario, timestamp
```

### 4.2 Registro de aplicación de dosis

```
Operador abre "Registrar aplicación"
  → Ingresa DNI
      → [Hit padrón]  muestra nombre/apellido pre-completado (solo lectura)
      → [Miss padrón] habilita campos manuales nombre/apellido
  → Selecciona vacuna (desplegable)
  → Centro pre-seleccionado según usuario logueado
  → Confirma
      → Sistema verifica stock disponible (SELECT ... FOR UPDATE)
          → [quantity = 0] Error bloqueante: "Sin dosis disponibles para esta vacuna"
          → [quantity > 0] Transacción atómica:
              1. UPDATE vaccine_stock SET quantity = quantity - 1
              2. INSERT stock_movements (tipo=EGRESO, dni, usuario, timestamp)
              3. POST a API Provincia con payload de aplicación
              4. UPDATE stock_movements SET province_api_status = resultado
```

⚠️ **Decisión crítica — estrategia ante fallo de API Provincia:**

| Opción | Comportamiento | Trade-off |
|---|---|---|
| A) Síncrono, rollback si falla | Stock no se descuenta si API Provincia falla | Consistencia total; la carga bloquea hasta respuesta de Provincia |
| B) Síncrono, sin rollback | Stock descontado siempre; se registra el error | Simple; puede quedar stock descontado con envío fallido |
| C) Asíncrono con reintentos | Stock descontado; envío en background | UX fluida; requiere cola y lógica de reintentos |

> Recomendación para discutir: **Opción B** para MVP (más simple), con campo `province_api_status` en movimientos para detectar y reintentar manualmente fallos. Opción C en v2.

### 4.3 Consulta de stock

```
Usuario abre "Stock disponible"
  → [Operador]     Ve solo su centro
  → [Coordinador]  Selector: centro específico | todos los centros
  → Tabla: vacuna | dosis disponibles | último movimiento
```

---

## 5. Modelo de datos

### Tabla existente — solo lectura

```sql
-- Esquema: health (existente, no modificar)
TABLE health.dim_vaccines (
  vaccine_id        serial4 PRIMARY KEY,
  vaccine_id_sys    int4 NOT NULL,     -- ID en sistema provincial (para payload a API Provincia)
  name              text NOT NULL,     -- nombre para desplegables
  vaccine_id_nomivac int4 NULL         -- ID en NOMIVAC
);
```

### Tablas nuevas — esquema `stock` (propuesto)

```sql
-- Centros de salud
CREATE TABLE stock.centers (
  id        SERIAL PRIMARY KEY,
  name      TEXT NOT NULL,
  active    BOOLEAN NOT NULL DEFAULT true
);

-- Stock por centro y vacuna (cantidad simple, sin lotes)
CREATE TABLE stock.vaccine_stock (
  center_id   INT NOT NULL REFERENCES stock.centers(id),
  vaccine_id  INT NOT NULL,           -- FK lógica a health.dim_vaccines.vaccine_id
  quantity    INT NOT NULL DEFAULT 0 CHECK (quantity >= 0),
  updated_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (center_id, vaccine_id)
);

-- Movimientos (auditoría simple)
CREATE TABLE stock.movements (
  id                   SERIAL PRIMARY KEY,
  center_id            INT NOT NULL REFERENCES stock.centers(id),
  vaccine_id           INT NOT NULL,  -- FK lógica a health.dim_vaccines.vaccine_id
  type                 TEXT NOT NULL CHECK (type IN ('INGRESO', 'EGRESO')),
  quantity             INT NOT NULL,
  citizen_dni          TEXT,          -- NULL si es INGRESO
  citizen_name         TEXT,          -- nombre cargado (del padrón o manual)
  user_id              INT NOT NULL REFERENCES stock.users(id),
  province_api_status  TEXT CHECK (province_api_status IN ('SUCCESS', 'ERROR', 'PENDING', 'N/A')),
  created_at           TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Usuarios
CREATE TABLE stock.users (
  id         SERIAL PRIMARY KEY,
  username   TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  role       TEXT NOT NULL CHECK (role IN ('operator', 'coordinator')),
  center_id  INT REFERENCES stock.centers(id), -- NULL si coordinador
  active     BOOLEAN NOT NULL DEFAULT true
);
```

**Notas del esquema:**
- `vaccine_stock.quantity >= 0` como constraint en DB — el sistema nunca permite stock negativo
- FK a `health.dim_vaccines` es lógica (cross-schema); se valida en capa de aplicación
- No hay columnas de lote ni vencimiento — simplificación explícita de v1
- `province_api_status = 'N/A'` para movimientos de tipo INGRESO

❓ ¿Los centros de salud ya existen en alguna tabla del Data Mesh o hay que cargarlos manualmente al iniciar?
❓ ¿El padrón local es acceso directo a tabla PostgreSQL o pasa por una API interna?

---

## 6. Contratos de API (NestJS)

> Endpoints definitivos una vez resuelta la estrategia de fallo de API Provincia (sección 4.2).

### Catálogo (lectura desde tablas existentes)

```
GET /vaccines
→ SELECT vaccine_id, name FROM health.dim_vaccines ORDER BY name
→ [{ vaccineId, name }]

GET /centers
→ SELECT id, name FROM stock.centers WHERE active = true ORDER BY name
→ [{ centerId, name }]
```

### Stock

```
GET /stock
→ [Coordinador] stock de todos los centros
→ [Operador]    stock de su centro (extraído del JWT)
→ [{ centerId, centerName, vaccineId, vaccineName, quantity, updatedAt }]

GET /stock/:centerId
→ stock de un centro específico (coordinador o mismo centro del operador)
```

### Ingreso de stock

```
POST /stock/ingest
Body: { centerId: number, vaccineId: number, quantity: number }

→ UPDATE vaccine_stock ... + INSERT movements (INGRESO)
→ { centerId, vaccineId, newQuantity }
```

### Aplicación de dosis

```
POST /applications
Body: {
  vaccineId:    number,
  citizenDni:   string | null,
  citizenName:  string,          -- del padrón o ingresado manualmente
  centerId:     number           -- del JWT del operador; coordinador puede especificarlo
}

Response 200:
{ movementId, stockRemaining, provinceApiStatus: 'SUCCESS' | 'ERROR' }

Response 409:
{ error: 'INSUFFICIENT_STOCK', vaccineId, centerId, currentQuantity: 0 }
```

### Padrón

```
GET /citizens/:dni
→ Busca en tabla de padrón local
→ 200: { dni, firstName, lastName }
→ 404: ciudadano no encontrado (habilita carga manual en el front, no es error bloqueante)
```

---

## 7. Integración con API Provincia

- **Trigger:** paso 3 de la transacción en `POST /applications`
- **Payload:** usa `health.dim_vaccines.vaccine_id_sys` como identificador provincial
- ❓ ¿El contrato de la API Provincia ya está documentado? ¿Es el mismo que se usa en el módulo de notificaciones?
- ❓ ¿Requiere autenticación propia (token, certificado)?

---

## 8. Stack técnico

| Capa | Tecnología |
|---|---|
| Backend | NestJS + TypeORM o Kysely |
| Frontend | React + Tailwind CSS (mobile-first) |
| Base de datos | PostgreSQL — esquema `stock` sobre instancia existente |
| Auth | JWT local (guard NestJS) |
| Estructura | Monorepo (apps/api + apps/web) |

❓ ¿TypeORM o Kysely/Drizzle para el backend? (TypeORM ya es conocido; Kysely da más control sobre queries con transacciones)
❓ ¿Turborepo o Nx para el monorepo, o estructura manual con workspaces de npm?

---

## 9. Preguntas bloqueantes (resolver antes de generar contratos finales)

| # | Pregunta | Impacta en |
|---|---|---|
| 1 | ¿Estrategia ante fallo de API Provincia? (opción A/B/C — ver 4.2) | Contrato `POST /applications`, transacción en DB |
| 2 | ¿Los centros ya están en alguna tabla existente? | Migraciones, carga inicial |
| 3 | ¿Padrón como tabla directa o API interna? | Diseño del servicio `CitizensService` |
| 4 | ¿Sistema de usuarios propio o corporativo? | Módulo de auth completo |
| 5 | ¿Contrato de API Provincia ya documentado? | `ProvinceApiService`, payload de `POST /applications` |

---

## 10. Próximos pasos (orden SDD)

```
1. Resolver preguntas bloqueantes (sección 9)
2. Cerrar esquema SQL → generar migraciones
3. Definir OpenAPI spec completo (Swagger decorators en NestJS)
4. Scaffolding monorepo: apps/api (NestJS) + apps/web (React)
5. Implementar módulos en orden: stock → applications → citizens
6. Tests de integración contra contrato antes de conectar API Provincia
7. Conectar API Provincia + padrón
```