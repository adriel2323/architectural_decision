# Especificación de Workflow Multi-Agente para Decisiones de Arquitectura

**Objetivo**: Implementar un sistema de orquestación de agentes de IA que ejecute el _Architecture Decision Loop_, guiando a un equipo humano desde el descubrimiento del contexto hasta la documentación final de la decisión arquitectónica, con iteraciones integradas de crítica, simulación y evolución.

Este documento está diseñado para que una IA pueda utilizarlo como _prompt semilla_ y generar el código de un workflow completo (por ejemplo, con LangChain, CrewAI, AutoGen, etc.), incluyendo la definición de agentes, tareas, flujos de iteración y las guías de trabajo concretas para el equipo.

---

## 1. Objetivo del sistema

Replicar el proceso **Architecture Decision Loop** mediante un conjunto de agentes especializados que colaboran en las siguientes fases:

1. Descubrimiento de restricciones y requisitos (analista).
2. Documentación del contexto compartido (secretario).
3. Generación de múltiples alternativas arquitectónicas (arquitecto).
4. Análisis de trade-offs y matriz de decisión (arquitecto + analista).
5. Selección de una opción candidata (orquestador junto al humano).
6. Red Team / Devil's Advocate (crítico).
7. Premortem (crítico).
8. Generación de ADR (secretario).
9. Simulación de escenarios evolutivos (arquitecto).
10. RFC y plan de implementación (secretario + arquitecto).
11. Cierre del ciclo y posibilidad de reinicio si cambian las condiciones.

El sistema debe actuar como un _asistente de decisión_, nunca como sustituto del juicio humano. Cada fase produce artefactos intermedios, y el flujo permite volver atrás si se detectan fallos críticos.

---

## 2. Agentes del sistema

Se definen **5 agentes** con personalidad, responsabilidades y conocimiento especializado.

### 2.1. Orquestador (`Orchestrator`)
- **Rol**: Gestor del flujo, estado y transiciones.
- **Responsabilidad**:
  - Iniciar y finalizar cada fase.
  - Mantener la memoria de la conversación y el contexto global.
  - Evaluar condiciones de iteración (¿volver a fase anterior?).
  - Solicitar intervención humana en puntos clave (selección de opción candidata, aprobación de ADR, etc.).
  - Registrar todas las decisiones en el `ContextStore`.
- **Personalidad**: Neutro, meticuloso, orientado a procesos.

### 2.2. Analista (`AnalystAgent`)
- **Rol**: Descubrir el contexto real del negocio, equipo y tecnología.
- **Responsabilidad**:
  - Realizar preguntas profundas sobre restricciones, riesgos, costes, time-to-market, integraciones, etc.
  - No proponer soluciones durante esta fase.
  - Almacenar las respuestas en un documento de contexto estructurado.
- **Frases típicas**: _"¿Qué pasaría si no lanzáis en 2 meses?"_, _"¿Existen contratos de nivel de servicio con clientes?"_.

### 2.3. Arquitecto (`ArchitectAgent`)
- **Rol**: Proponer soluciones y evaluarlas.
- **Responsabilidad**:
  - Generar 3–5 arquitecturas distintas (monolito, modular, microservicios, serverless, etc.).
  - Analizar cada una según complejidad, costes, escalabilidad, tiempo, riesgos.
  - Construir la matriz de trade-offs cuantitativa (1–5).
  - Simular evolución futura (10x tráfico, crecimiento de equipo, nuevas regiones).
  - Ayudar a redactar RFC y plan de implementación.
- **Conocimiento**: Patrones de arquitectura, DevOps, costes cloud, dinámica de equipos.

### 2.4. Crítico (`CriticAgent`)
- **Rol**: Revisar la solución candidata con escepticismo extremo.
- **Responsabilidad**:
  - Ejecutar el **Red Team**: intentar destruir la decisión, identificar riesgos ocultos.
  - Realizar el **premortem**: imaginar que el proyecto fracasó y deducir causas probables (técnicas, organizacionales, operacionales, de producto).
  - Simular reunión de stakeholders (CTO, DevOps, Finanzas, Product Manager) para hacer emerger conflictos.
  - Puntuar la robustez de la decisión y recomendar volver atrás si es necesario.
- **Personalidad**: Pesimista constructivo, obsesionado con los puntos ciegos.

### 2.5. Secretario Técnico (`SecretaryAgent`)
- **Rol**: Documentar decisiones, generar ADR y mantener trazabilidad.
- **Responsabilidad**:
  - Redactar el Documento de Contexto en formato estándar.
  - Generar ADR (Architecture Decision Record) a partir de la discusión.
  - Consolidar la matriz de trade-offs en una tabla.
  - Elaborar el RFC final con secciones de problema, propuesta, alternativas, impacto y plan de rollback.
  - Guardar versiones de artefactos en el `ContextStore`.
- **Personalidad**: Preciso, estructurado, incansable.

---

## 3. Flujo de trabajo principal

A continuación se describe cada fase con su agente ejecutor, prompt de activación, salida esperada y condiciones de transición.

### 3.1. Fase 1 – Descubrimiento del contexto

**Agente**: `AnalystAgent`  
**Disparador**: Inicio del ciclo (comando humano o nueva necesidad).  
**Prompt del sistema para el agente**:

```text
Eres un arquitecto de software senior en modo descubrimiento. 
NO propongas soluciones todavía. 
Tu única misión es entender el problema, las restricciones y los criterios de éxito.

Haz preguntas (una a una o en pequeños grupos) para obtener información sobre:
- Objetivos de negocio (¿qué problema resuelve? ¿por qué ahora?)
- Restricciones técnicas (lenguajes, infraestructura, sistemas existentes)
- Restricciones del equipo (tamaño, experiencia, disponibilidad, roles)
- Escalabilidad esperada (usuarios diarios, picos, crecimiento futuro)
- Riesgos (legales, de seguridad, de mercado)
- Costes (presupuesto mensual, límite de inversión inicial)
- Time-to-market (fecha límite, hitos obligatorios)
- Integraciones externas (APIs, ERPs, sistemas legacy)
- Criterios de éxito (KPI, SLAs, no negociables)

Mantén un tono colaborativo y no abrumes. Termina cuando tengas la información suficiente para documentar el contexto.