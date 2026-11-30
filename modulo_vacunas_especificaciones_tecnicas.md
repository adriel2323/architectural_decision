# Módulo Stock de Vacunas — Especificaciones Técnicas

**Subsistema del Sistema de Notificaciones de Vacunación (NOMIVAC)**

| | |
|---|---|
| **Fecha** | 17 de junio de 2026 |
| **Elaborado por** | Equipo de Datos y Desarrollo — Secretaría de Innovación |
| **Destinatario** | Coordinación de Desarrollo |
| **Estado** | Pendiente de aprobación |
| **Versión** | 1.0 — MVP |

---

## 1. Situación Actual

El municipio cuenta con un sistema de notificaciones de vacunación (NOMIVAC) capaz de identificar qué ciudadano debe recibir una dosis según su calendario. Sin embargo, no existe ningún registro digital del stock de dosis disponibles por centro de salud. Esto impide saber, en el momento de emitir una notificación, si el centro al que se derivará al ciudadano cuenta efectivamente con la vacuna.

| Situación actual | Impacto |
|---|---|
| Sin registro de stock por centro | No se sabe si hay dosis disponibles antes de notificar al ciudadano |
| Control de stock manual o inexistente | Riesgo de notificar cuando el centro no tiene dosis |
| Carga a API Provincia desacoplada del stock | No hay descuento automático al registrar una aplicación |

---

## 2. Alcance del MVP

### Incluido

- Ingreso de stock por centro y vacuna (sin trazabilidad de lotes ni vencimientos en esta versión).
- Registro de aplicación de dosis: descuento de stock y envío a API Provincia en una sola operación atómica.
- Consulta de stock disponible por centro o por la totalidad de las sedes municipales.
- Búsqueda de ciudadano por DNI contra el padrón local; acceso manual como alternativa si el DNI no está registrado.
- Autenticación por usuario con roles diferenciados; acceso web desde cualquier dispositivo.

### Fuera de alcance en v1

- Trazabilidad de lotes o FIFO por vencimiento.
- Alertas automáticas por stock bajo.
- Integración con NOMIVAC para bloquear notificaciones sin stock disponible.
- Aplicación móvil nativa.

---

## 3. Actores y Roles

| Rol | Acciones |
|---|---|
| **Operador de centro** | Ingresar stock, registrar aplicación de dosis, consultar stock de su propio centro |
| **Coordinador municipal** | Consultar stock de todos los centros (solo lectura) |
| **Sistema interno** | Leer disponibilidad de stock desde NOMIVAC (integración futura) |

---

## 4. Flujos Principales

### 4.1 Ingreso de Stock

El operador registra la llegada de un lote de vacunas al centro de salud.

```
Operador abre "Ingreso de stock"
  → Selecciona centro de salud          [desplegable]
  → Selecciona vacuna                   [desplegable — desde health.dim_vaccines.name]
  → Ingresa cantidad de dosis
  → Confirma
       → UPDATE vaccine_stock SET quantity = quantity + N
       → INSERT movements (tipo=INGRESO, cantidad, usuario, timestamp)
```

### 4.2 Registro de Aplicación de Dosis

Operación central del módulo: descuenta stock y envía el registro a la API de Provincia en una transacción atómica.

```
Operador abre "Registrar aplicación"
  → Ingresa DNI del ciudadano
       → [Hit padrón]  nombre/apellido pre-completado (solo lectura)
       → [Miss padrón] habilita campos manuales nombre/apellido
  → Selecciona vacuna              [desplegable]
  → Centro pre-seleccionado según usuario logueado
  → Confirma
       → Verifica stock (SELECT ... FOR UPDATE)
            → [quantity = 0]  Error: "Sin dosis disponibles"
            → [quantity > 0]  Transacción atómica:
                 1. UPDATE vaccine_stock SET quantity = quantity - 1
                 2. INSERT movements (tipo=EGRESO, dni, usuario, timestamp)
                 3. POST → API Provincia (payload con vaccine_id_sys)
                 4. UPDATE movements SET province_api_status = resultado
```

**Estrategia ante fallo de API Provincia:**

| Opción | Comportamiento | Ventaja | Desventaja |
|---|---|---|---|
| A | Síncrono + rollback si falla | Consistencia total | Bloquea al usuario hasta respuesta de Provincia |
| **B — MVP** | **Síncrono, sin rollback** | **Simple de implementar** | **Stock descontado aunque el envío falle** |
| C | Asíncrono con reintentos | UX fluida y resiliente | Requiere cola y lógica de reintentos |

> Se propone la **Opción B** para el MVP: el stock se descuenta siempre y el resultado del envío a API Provincia queda registrado en `province_api_status`, habilitando la detección y reintento manual de fallos. La Opción C se reserva para v2.

### 4.3 Consulta de Stock

```
Usuario abre "Stock disponible"
  → [Operador]      Ve solo su centro
  → [Coordinador]   Selector: centro específico | todos los centros
  → Tabla resultado: vacuna | dosis disponibles | último movimiento
```

---

## 5. Modelo de Datos

### 5.1 Tabla existente (solo lectura)

El catálogo de vacunas ya se encuentra disponible en el esquema `health`. No se crea ni se modifica.

```sql
-- Esquema: health (existente, no modificar)
TABLE health.dim_vaccines (
  vaccine_id         serial4  PRIMARY KEY,
  vaccine_id_sys     int4     NOT NULL,   -- ID provincial (usado en payload a API Provincia)
  name               text     NOT NULL,   -- nombre para desplegables
  vaccine_id_nomivac int4     NULL        -- ID en NOMIVAC
);
```

### 5.2 Tablas nuevas — esquema `stock`

Se propone un esquema dedicado `stock` sobre la instancia PostgreSQL existente.

```sql
-- Centros de salud
CREATE TABLE stock.centers (
  id      SERIAL  PRIMARY KEY,
  name    TEXT    NOT NULL,
  active  BOOLEAN NOT NULL DEFAULT true
);

-- Stock por centro y vacuna (cantidad simple, sin lotes)
CREATE TABLE stock.vaccine_stock (
  center_id   INT  NOT NULL REFERENCES stock.centers(id),
  vaccine_id  INT  NOT NULL,  -- FK lógica a health.dim_vaccines.vaccine_id
  quantity    INT  NOT NULL DEFAULT 0 CHECK (quantity >= 0),
  updated_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (center_id, vaccine_id)
);

-- Movimientos (auditoría simple)
CREATE TABLE stock.movements (
  id                  SERIAL PRIMARY KEY,
  center_id           INT  NOT NULL REFERENCES stock.centers(id),
  vaccine_id          INT  NOT NULL,
  type                TEXT NOT NULL CHECK (type IN ('INGRESO', 'EGRESO')),
  quantity            INT  NOT NULL,
  citizen_dni         TEXT,
  citizen_name        TEXT,
  user_id             INT  NOT NULL REFERENCES stock.users(id),
  province_api_status TEXT CHECK (province_api_status IN ('SUCCESS','ERROR','PENDING','N/A')),
  created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Usuarios
CREATE TABLE stock.users (
  id            SERIAL PRIMARY KEY,
  username      TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  role          TEXT NOT NULL CHECK (role IN ('operator', 'coordinator')),
  center_id     INT  REFERENCES stock.centers(id),  -- NULL si coordinador
  active        BOOLEAN NOT NULL DEFAULT true
);
```

**Decisiones de diseño:**

| Decisión | Justificación |
|---|---|
| `quantity >= 0` como constraint en DB | El sistema nunca permite stock negativo; el control es en base de datos, no solo en aplicación |
| FK a `health.dim_vaccines` es lógica | Esquemas distintos; la validez del `vaccine_id` se garantiza en la capa de servicio |
| Sin columnas de lote ni vencimiento | Simplificación explícita de v1; se incorporan en iteración posterior si se requiere |
| `province_api_status = 'N/A'` en INGRESO | Permite distinguir movimientos sin envío a Provincia de los que fallaron |

---

## 6. Contratos de API (NestJS)

### 6.1 Catálogo — desplegables

```
GET /vaccines
  → SELECT vaccine_id, name FROM health.dim_vaccines ORDER BY name
  → [{ vaccineId, name }]

GET /centers
  → SELECT id, name FROM stock.centers WHERE active = true ORDER BY name
  → [{ centerId, name }]
```

### 6.2 Stock

```
GET /stock
  → [Coordinador] todos los centros
  → [Operador]    solo su centro (extraído del JWT)
  → [{ centerId, centerName, vaccineId, vaccineName, quantity, updatedAt }]

GET /stock/:centerId
  → Stock de un centro específico
```

### 6.3 Ingreso de stock

```
POST /stock/ingest
Body:     { centerId: number, vaccineId: number, quantity: number }
Response: { centerId, vaccineId, newQuantity }
```

### 6.4 Aplicación de dosis

```
POST /applications
Body: {
  vaccineId:   number,
  citizenDni:  string | null,
  citizenName: string,
  centerId:    number
}

Response 200: { movementId, stockRemaining, provinceApiStatus }
Response 409: { error: 'INSUFFICIENT_STOCK', vaccineId, centerId, currentQuantity: 0 }
```

### 6.5 Padrón

```
GET /citizens/:dni
  → 200: { dni, firstName, lastName }
  → 404: ciudadano no encontrado — habilita carga manual (no es error bloqueante)
```

---

## 7. Integraciones Externas

| Sistema | Dirección | Detalle |
|---|---|---|
| API Provincia | Saliente | POST al confirmar aplicación; usa `vaccine_id_sys` como identificador; resultado registrado en `province_api_status` |
| Padrón local (PostgreSQL) | Entrante | Consulta por DNI; fallback a carga manual si no se encuentra registro |
| NOMIVAC (futuro) | Entrante | El sistema de notificaciones podrá consultar disponibilidad antes de emitir alertas al ciudadano |

---

## 8. Stack Técnico Propuesto

| Capa | Tecnología | Justificación |
|---|---|---|
| Backend | NestJS | Stack del equipo; consistente con otros módulos del ecosistema |
| Frontend | React + Tailwind CSS | Mobile-first; accesible desde cualquier dispositivo sin app nativa |
| Base de datos | PostgreSQL — esquema `stock` | Instancia existente; transacciones ACID para consistencia de stock |
| Autenticación | JWT + guards NestJS | Sesión por rol; centro asociado al token del operador |
| Estructura | Monorepo (apps/api + apps/web) | Co-despliegue y dependencias compartidas (tipos, validaciones) |

---

## 9. Criterios de Éxito

- Existencia de registro digital de stock por centro de salud, accesible en tiempo real.
- Toda aplicación de dosis registrada descuenta automáticamente el stock del centro correspondiente.
- El operador puede completar el flujo de registro de aplicación en menos de 60 segundos desde cualquier dispositivo.
- El sistema bloquea el registro cuando no hay dosis disponibles, sin posibilidad de generar stock negativo.
- El coordinador municipal puede consultar el estado de stock de todos los centros desde una única pantalla.
- Los fallos de API Provincia quedan registrados y son identificables para reintento manual.

---

## 10. Solicitud de Aprobación

Se solicita al Coordinador de Desarrollo la revisión y aprobación de las presentes especificaciones, a fin de habilitar el scaffolding del monorepo y el inicio de la implementación del MVP.

| | |
|---|---|
| **Elaborado por** | Equipo de Datos y Desarrollo — Secretaría de Innovación y Ciudad Inteligente |
| **Aprobado por** | Coordinación de Desarrollo |
| **Fecha de aprobación** | _____________________________ |