# Plan de desarrollo por fases — Agente LLM 2026

Plan basado en el [PRD](PRD.MD), con **módulos entregables por fase** que permiten pruebas incrementales sin bloquear el resto del desarrollo.

---

## Resumen de fases


| Fase | Nombre breve                 | Entregable principal                  | Criterio de prueba                    | Estado        |
| ---- | ---------------------------- | ------------------------------------- | ------------------------------------- | ------------- |
| 1    | Fundamentos y auth           | API Django + auth + MariaDB           | Login y endpoints protegidos          | ✅ Desarrollada |
| 2    | Catálogo de LLMs             | Panel LLMs + primer mensaje al modelo | Enviar mensaje y recibir respuesta    | ✅ Desarrollada |
| 3    | RAG y base vectorial         | Ingesta + búsqueda semántica + citas  | Pregunta sobre documentos con fuentes | ✅ Desarrollada |
| 4    | Agente ReAct + tools         | Conversación multiturno + 2–3 tools   | Diálogo y uso automático de tools     | ✅ Desarrollada |
| 5    | APIs y fuentes estructuradas | Conexiones API + panel + tool         | Consulta que use API configurada      | ✅ Desarrollada |
| 6    | Integración MCP              | Servidores MCP registrables + tool    | Agente invoca herramienta MCP         | Pendiente     |
| 7    | Entregables y perfiles       | Resúmenes, tablas, formato por perfil | Reporte ejecutivo/operativo           | Pendiente     |
| 8    | Roles y seguridad            | RBAC + filtrado sensible              | Distinto acceso por rol               | ⚠️ Parcial    |
| 9    | Evaluación y métricas        | Benchmark + métricas de calidad       | Ejecutar benchmark y ver resultados   | Pendiente     |
| 10   | Observabilidad y ops         | Logs, workers, documentación          | Ingesta async y trazabilidad          | Pendiente     |


---

## Fase 1 — Fundamentos y autenticación

**Estado:** ✅ Desarrollada

**Objetivo:** Proyecto Django operativo, base relacional y autenticación para poder probar el resto de módulos de forma segura.

**Módulos:**

1. **Proyecto Django**
  - Python 3.11+, Django + Django REST Framework.
  - Estructura de apps: `core`, `users`, `conversations` (solo esqueleto).
  - Configuración por entorno (`.env`).
2. **Base de datos relacional**
  - MariaDB como BD principal.
  - Modelos iniciales: `User` (o extensión de AbstractUser), `Role` (para Fase 8).
3. **Autenticación**
  - JWT (o sesiones Django) para login/logout.
  - Endpoints: `POST /auth/login`, `POST /auth/refresh`, `GET /auth/me`.
  - Protección de rutas con permisos básicos.
4. **API base**
  - Health check: `GET /health`.
  - Versión de API y documentación OpenAPI (Swagger) mínima.

**Requisitos cubiertos:** RNF-01 (stack), RNF-04 (auth), parte de RNF-08.

**Pruebas sugeridas:**

- Registrar/usar usuario y obtener token.
- Llamar a un endpoint protegido con y sin token.
- Ver documentación Swagger.

**Duración estimada:** 1–2 semanas.

---

## Fase 2 — Catálogo de servidores de lenguaje (LLM)

**Estado:** ✅ Desarrollada

**Objetivo:** Poder configurar proveedores de LLM desde un panel y enviar un mensaje simple al modelo sin agente aún.

**Módulos:**

1. **Modelo y administración de LLMs**
  - Modelo `LLMConnection`: nombre, proveedor, URL, API key (cifrada), modelo por defecto, temperatura, max_tokens, activo.
  - Panel de administración (Django admin o panel dedicado): CRUD, activar/desactivar, marcar “por defecto”.
2. **Integración LangChain unificada**
  - Factory que, dado un registro de `LLMConnection`, instancie el chat correcto: `ChatOpenAI`, `ChatAnthropic`, `ChatGoogleGenerativeAI`, `ChatGroq`, `ChatOllama`.
  - Carga de API keys desde BD cifrada.
3. **Endpoint de prueba**
  - `POST /api/chat/test-llm`: recibe `connection_id` (opcional) y `message`; devuelve respuesta del modelo.
  - Sin memoria ni herramientas; solo validar conectividad y respuesta.

**Requisitos cubiertos:** RF-06, RNF-01 (proveedores LLM), RNF-05 (configurabilidad).

**Pruebas sugeridas:**

- Crear conexión a OpenAI/Ollama, activarla como defecto.
- Enviar un mensaje por `test-llm` y ver respuesta.
- Cambiar de proveedor y repetir.

**Duración estimada:** 1–2 semanas.

---

## Fase 3 — RAG y base de datos vectorial

**Estado:** ✅ Desarrollada

**Objetivo:** Ingesta de documentos, indexación en base vectorial propia y respuestas con recuperación semántica y citas a fuentes.

**Módulos:**

1. **Base de datos vectorial**
  - Instancia propia (ChromaDB) para el proyecto.
  - Modelo en MariaDB para metadatos de documentos indexados (nombre, tipo, fecha, estado).
2. **Pipeline de ingesta**
  - Carga de archivos: PDF, Word, texto plano, CSV (RF-10).
  - Fragmentación (chunking) configurable.
  - Generación de embeddings con modelo configurable (p. ej. desde LangChain).
  - Inserción en vectorial + guardado de metadatos (documento, sección, página si aplica).
  - Reindexación bajo demanda (y luego periódica en Fase 10).
3. **Herramienta de búsqueda RAG**
  - Función/herramienta que recibe query, busca en vectorial, devuelve fragmentos + metadatos (documento, sección, página).
  - Formato estable para “citas” que usará el agente.
4. **Endpoint RAG standalone (sin agente)**
  - `POST /api/rag/query`: query + opcionalmente filtros; respuesta con fragmentos y fuentes.
  - Opcional: respuesta generada por LLM usando solo esos fragmentos (pipeline RAG simple) para validar end-to-end.

**Requisitos cubiertos:** Objetivo 1 (fuente no estructurada), RF-02, RF-10, parte de Objetivo 2 (RAG y citas).

**Pruebas sugeridas:**

- Subir 2–3 documentos, ejecutar reindexación.
- Hacer consultas por `rag/query` y comprobar que las fuentes citadas coinciden con los fragmentos.
- Si hay pipeline RAG simple: pregunta en lenguaje natural y respuesta con referencias.

**Duración estimada:** 2–3 semanas.

---

## Fase 4 — Agente ReAct y herramientas básicas

**Estado:** ✅ Desarrollada

**Objetivo:** Agente que mantiene contexto, planifica y usa varias herramientas (RAG, cálculo, etc.) en ciclo ReAct.

**Módulos:**

1. **Grafo del agente**
  - Uso del agente ReAct pre-construido de `langgraph.prebuilt` (RF-07).
  - Estado: historial de mensajes, resultado de herramientas.
  - Integración con el catálogo de LLM (Fase 2).
2. **Herramientas (tools) iniciales**
  - Búsqueda en documentos (RAG de Fase 3).
  - Calculadora o evaluación de expresiones (para pruebas).
  - Opcional: una tool “información del sistema” (fecha, versión) para validar orquestación.
3. **Gestión de contexto (memoria)**
  - Persistencia de conversación por sesión (RF-01).
  - Modelos: `Conversation`, `Message` (rol, contenido, timestamp, metadatos).
  - Skills de contexto: decidir qué retener/resumir en ventana de contexto (implementables como nodos o preprocesadores).
4. **API de conversación**
  - `POST /api/conversations`: crear conversación.
  - `POST /api/conversations/{id}/messages`: enviar mensaje; ejecuta agente y devuelve respuesta.
  - Respuesta incluye citas cuando se use RAG (trazabilidad).
5. **Feedback de estado (RNF-03)**
  - Mientras el agente procesa: indicador de estado (p. ej. “Buscando en documentos…”, “Calculando…”) vía SSE o polling de estado.

**Requisitos cubiertos:** Objetivo 3 (razonamiento y tools), RF-01, RF-07, RNF-03 (feedback de estado).

**Pruebas sugeridas:**

- Pregunta que requiera solo RAG: ver que cita fuentes.
- Pregunta que combine RAG + cálculo: ver pasos en logs y respuesta coherente.
- Varios turnos en la misma conversación: ver que el agente usa el contexto.

**Duración estimada:** 2–3 semanas.

---

## Fase 5 — Fuentes estructuradas (APIs REST)

**Estado:** ✅ Desarrollada

**Objetivo:** Conexiones configurables a APIs REST y una herramienta que el agente use para consultar datos estructurados.

**Módulos:**

1. **Modelo de conexiones API**
  - `APIConnection`: nombre, URL base, método de autenticación, credenciales cifradas, parámetros por defecto, activo.
  - Panel de administración: CRUD, activar/desactivar (RF-05).
2. **Herramienta de consulta a API**
  - Tool que recibe: conexión (o id), path, parámetros (filtros fecha, producto, área, etc.).
  - Ejecuta la petición, devuelve resultado normalizado al agente.
  - Manejo de errores y timeouts.
3. **Catálogo de herramientas por conexión**
  - Las tools de API disponibles para el agente se derivan de las conexiones activas (y permisos en Fase 8).
  - Documentación de cada tool (descripción, parámetros) para el LLM.
4. **Pruebas con API de ejemplo**
  - API REST de prueba (mock o ERP/CRM real) para validar flujo completo.

**Requisitos cubiertos:** Objetivo 1 (fuente estructurada), RF-03, RF-05.

**Pruebas sugeridas:**

- Registrar una API (ej. JSONPlaceholder o API interna), activarla.
- Pregunta en lenguaje natural que requiera esos datos; ver que el agente invoca la tool y responde con datos de la API.

**Duración estimada:** 1,5–2 semanas.

---

## Fase 6 — Integración MCP (Model Context Protocol)

**Estado:** Pendiente

**Objetivo:** Registrar servidores MCP y exponer sus herramientas al agente de forma estandarizada.

**Módulos:**

1. **Modelo y administración MCP**
  - `MCPConnection`: nombre, URL o comando, parámetros, credenciales cifradas, activo.
  - Panel: CRUD, activar/desactivar (RF-04, RF-05).
2. **Cliente MCP**
  - Conexión a servidores MCP registrados; listado de tools y recursos que exponen.
  - Invocación de herramientas MCP con parámetros que el agente proporcione.
3. **Herramientas MCP en el agente**
  - Registrar dinámicamente las tools de cada servidor MCP activo en el grafo del agente.
  - Descripción y parámetros para el prompt del agente.
4. **Seguridad**
  - Validación de qué servidores MCP puede usar cada rol (preparación para Fase 8).

**Requisitos cubiertos:** RF-04, RF-05, RF-07 (herramientas MCP).

**Pruebas sugeridas:**

- Registrar un servidor MCP de prueba (ej. filesystem o uno simple).
  - Pregunta que requiera usar una tool MCP; ver invocación y respuesta correcta.

**Duración estimada:** 2 semanas.

---

## Fase 7 — Generación de entregables y perfiles

**Estado:** Pendiente

**Objetivo:** Respuestas en formato ejecutivo u operativo: resúmenes, tablas, reportes breves.

**Módulos:**

1. **Perfiles de usuario**
  - Modelo o campo en usuario: perfil (operativo / gerencial).
  - Influencia en instrucciones del sistema y formato de salida.
2. **Plantillas y formateo**
  - Resumen ejecutivo: párrafos cortos, bullet points, conclusión.
  - Tabla comparativa: estructura de columnas/filas a partir de datos recuperados.
  - Reporte breve: título, secciones, fuentes al final.
3. **Tool o paso de “generación de entregable”**
  - El agente (o un nodo posterior) toma los datos ya recuperados y genera el formato según perfil.
  - Uso de LLM con prompt específico por tipo de entregable y perfil.
4. **API**
  - Mismo flujo de conversación; el usuario puede pedir explícitamente “resumen ejecutivo” o “tabla comparativa de X”.
  - Respuesta en Markdown/HTML o estructura JSON para el frontend.

**Requisitos cubiertos:** Objetivo 5, RF-08.

**Pruebas sugeridas:**

- Usuario “gerencial”: pedir resumen ejecutivo sobre un tema; ver formato corto y conclusión.
- Usuario “operativo”: pedir tabla con datos; ver tabla bien formada y fuentes.

**Duración estimada:** 1,5–2 semanas.

---

## Fase 8 — Control de acceso y seguridad

**Estado:** ⚠️ Parcial (modelo Role y User listos; pendiente aplicación en agente, filtrado sensible y auditoría)

**Objetivo:** Roles con permisos diferenciados y filtrado de datos sensibles.

**Módulos:**

1. **Modelo de roles y permisos**
  - Roles: administrador, analista, operador (RF-09).
  - Permisos: por tipo de fuente (RAG, API, MCP, SQL si se añade), por conexión concreta.
  - Asignación rol por usuario (en BD o integrado con Django auth).
2. **Aplicación en el agente**
  - Carga de herramientas permitidas según rol.
  - Filtrado de resultados: no exponer datos marcados como sensibles (p. ej. columnas/campos configurables).
  - Políticas: qué puede ver cada rol (lista blanca de conexiones/fuentes).
3. **Auditoría**
  - Log de cada consulta: usuario, rol, conversación, herramientas usadas, timestamp (RNF-04).
4. **Credenciales**
  - Verificar que API keys y credenciales de conexiones estén cifradas en reposo y no se expongan en logs ni respuestas.

**Requisitos cubiertos:** Objetivo 6, RF-09, RNF-04.

**Pruebas sugeridas:**

- Usuario “operador”: solo RAG y una API; no puede usar otra API ni MCP.
- Usuario “analista”: más fuentes; no ve campos financieros en respuestas.
- Revisar logs de auditoría por consulta.

**Duración estimada:** 2 semanas.

---

## Fase 9 — Evaluación y métricas de calidad

**Estado:** Pendiente

**Objetivo:** Métricas reproducibles de precisión, relevancia y latencia, y un benchmark ejecutable.

**Módulos:**

1. **Métricas**
  - Precisión: respuestas correctas vs. alucinaciones (evaluación manual o con LLM juez).
  - Relevancia: pertinencia de las fuentes citadas (ground truth o scoring).
  - Latencia: p50/p95 por tipo de consulta (simple RAG vs. multi-tool).
2. **Benchmark de preguntas**
  - Conjunto de preguntas de prueba (YAML/JSON) con categorías: RAG, API, multiturno, entregables.
  - Opcional: respuestas esperadas o criterios de evaluación.
3. **Runner de evaluación**
  - Script o comando que ejecuta el benchmark contra el agente, recoge métricas y genera reporte (JSON/Markdown).
  - Integrable en CI de forma opcional.
4. **Dashboard o informe**
  - Resumen de última ejecución: métricas globales, por categoría, latencias.
  - Histórico simple (archivos o tabla) para comparar entre versiones.

**Requisitos cubiertos:** Objetivo 7, RNF-07 (parcial).

**Pruebas sugeridas:**

- Ejecutar benchmark completo y revisar reporte.
- Introducir un cambio en el agente y comparar métricas antes/después.

**Duración estimada:** 1,5–2 semanas.

---

## Fase 10 — Observabilidad, workers y preparación para producción

**Estado:** Pendiente

**Objetivo:** Logging estructurado, trazabilidad, ingesta asíncrona y documentación lista para despliegue.

**Módulos:**

1. **Logging y trazabilidad**
  - Log estructurado (JSON) por paso: herramientas invocadas, fuentes, tiempos parciales (RNF-07).
  - Integración con LangSmith (o similar) para cadenas/grafos de LangChain/LangGraph.
  - Logs de auditoría ya implementados en Fase 8.
2. **Ingesta asíncrona**
  - Cola de trabajos (Celery o equivalente) para ingesta de documentos y reindexación.
  - Workers escalables; no bloquear la API (RNF-06).
  - Reindexación periódica (cron) opcional.
3. **Configuración y despliegue**
  - Variables de entorno documentadas; configuración de vectorial, MariaDB, broker de cola.
  - README con requisitos, instalación, configuración de cada componente (RNF-08).
  - OpenAPI/Swagger completo y actualizado.
4. **Rendimiento**
  - Revisión de objetivos RNF-03: <10 s consultas simples, <30 s complejas; vectorial con 100k+ fragmentos si aplica.
  - Ajustes de chunking, índices y caché si es necesario.

**Requisitos cubiertos:** RNF-03, RNF-06, RNF-07, RNF-08.

**Pruebas sugeridas:**

- Subir muchos documentos; ver que la ingesta se hace en background y no bloquea.
  - Ejecutar consultas y revisar logs y LangSmith.
  - Seguir README en un entorno limpio y levantar el sistema.

**Duración estimada:** 2–3 semanas.

---

## Orden de dependencias (resumen)

```
Fase 1 (Fundamentos)
    ↓
Fase 2 (LLMs) ─────────────────────────────────────────┐
    ↓                                                    ↓
Fase 3 (RAG) ──→ Fase 4 (Agente ReAct + tools) ──→ Fase 7 (Entregables)
    ↓                    ↓                              ↑
Fase 5 (APIs) ───────────┘                              │
    ↓                                                    │
Fase 6 (MCP) ───────────────────────────────────────────┘
    ↓
Fase 8 (Roles y seguridad)
    ↓
Fase 9 (Evaluación) ← puede ejecutarse en paralelo con 10
    ↓
Fase 10 (Observabilidad y ops)
```

---

## Próximos pasos recomendados

1. Crear el repositorio y la estructura de carpetas según Fase 1.
2. Definir convenciones de código (Django, nombres de apps, formato de commits).
3. Configurar CI mínimo (lint, tests) desde Fase 1.
4. Mantener un backlog por fase con historias de usuario derivadas de este plan y del PRD.

Si quieres, el siguiente paso puede ser bajar al detalle de la **Fase 1** (modelos, endpoints y listado de tareas técnicas) o generar un **backlog** en formato lista/Issues a partir de este plan.