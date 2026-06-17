# API de Ciudadanos v2  ·  `ciudadanos-api`

- **Estado:** en migración activa (v1 MySQL → v2 PostgreSQL)
- **Versión:** 3.3.0
- **Dueño:** equipo Sistemas / Municipalidad de San Nicolás
- **Tipo:** REST
- **Propósito:** gestiona el padrón municipal de ciudadanos — consulta, alta, actualización, geolocalización normalizada, documentos adjuntos e integración con sistemas externos (RENAPER, ANSES, ARCA, MI ARGENTINA).

## Cómo se usa

- **Endpoint / host:** `/api/v2/` (producción: `PORT=8085`; dev: `PORT=3005`)
- **Auth:** header `x-api-key` en todas las rutas. Las rutas admin usan la key del externo `id=1`.
- **Contrato / spec:** `docs_v2.md` en el repositorio
- **Docs:** `docs_v2.md` · [Postman collection](https://documenter.getpostman.com/view/26406559/2s9Xy3sBLF)
- **Health check:** `GET /api/status` — responde `200` si PostgreSQL y la BD analítica están disponibles, `503` si alguna está caída.

## Límites y SLA

- **Rate limit:** 300 req/min por API key (conteo en memoria; key ausente → por IP)
- **Límite de imagen:** archivos >500 KB se redimensionan a 800×800 px antes de subir
- **Máx. resultados búsqueda fuzzy:** 50 registros por llamada (parámetro `limit`)
- **Máx. registros por página (analítica):** 500 por defecto en `/agerange/contacts`

> El rate limit está en memoria de proceso. Con múltiples instancias (PM2 cluster / varios contenedores) cada proceso lleva su propio conteo — migrar a `rate-limit-redis` al escalar horizontalmente.

## Datos y acoplamiento

- **Fuente de verdad de:** padrón ciudadano municipal (`dbconsolidada`), geolocalización normalizada, identidades externas (FHIR), historial de documentos adjuntos, escolaridad, canales de comunicación y relaciones entre ciudadanos.
- **Depende de:**
  - PostgreSQL `dbconsolidada` — base principal v2
  - PostgreSQL `sndata_citizen_analytic` (schema `citizen`) — BD analítica de solo lectura para rangos etarios y vacunaciones
  - FTP — almacenamiento de archivos adjuntos (documentos e imágenes de ciudadanos)
  - Sistemas externos vía FHIR: RENAPER, ANSES, ARCA, MI ARGENTINA (catálogo administrable en `system_validations`)
- **Consumido por:** sistemas municipales internos habilitados con API key — cada consumidor (`Externals`) tiene roles y campos autorizados (`allowedFields`) configurados individualmente.

## Restricciones / notas para arquitectura

- **Control de campos por externo:** cada consumidor solo recibe los campos configurados en `allowedFields`. Sin esta configuración el acceso a datos de ciudadano devuelve `403 FORBIDDEN-NO-FIELD-PERMISSIONS`. Toda integración nueva debe configurar `allowedFields` antes de operar.
- **Doble base de datos:** la API mantiene simultáneamente una conexión MySQL (v1, legacy) y dos conexiones PostgreSQL (v2 + analítica). Las rutas `/api/` y `/api/v2/` conviven; no mezclar controladores ni modelos entre versiones.
- **Sin sistema de migraciones:** los cambios de esquema requieren edición manual de la BD. `SEQUELIZE_SYNC=true` corre un `alter: false` sync — no añade columnas nuevas.
- **BD analítica es de solo lectura:** nunca llamar `sync()` sobre esa conexión. Las tablas/vistas son externas (`uv_vaccinations_contacts`, `temp_age_range`).
- **Rate limit en memoria:** no apto para despliegues multi-instancia sin un store compartido (Redis).
- **Validación DNI/CUIT:** la API verifica que el DNI esté embebido en el CUIT antes de guardar. El parámetro `?force=true` omite esta validación y también la protección de inmutabilidad de `dni`/`cc` en actualizaciones — usar con precaución.
- **Búsqueda fuzzy:** requiere las extensiones `pg_trgm` y `unaccent` instaladas en PostgreSQL.
- **FTP obligatorio para archivos:** sin servidor FTP configurado, las rutas de subida y descarga de documentos fallan con `503 SERVICE-UNAVAILABLE-FTP`.
