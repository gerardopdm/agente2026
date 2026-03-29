# PRD Prototipo Agente LLM 2026

### Estado del desarrollo (por fases)

Según el [Plan de desarrollo por fases](PLAN_DESARROLLO_FASES.MD):

- **Fase 1 — Fundamentos y autenticación:** ✅ Desarrollada (API Django, MariaDB, JWT, health, OpenAPI).
- **Fase 2 — Catálogo de servidores LLM:** ✅ Desarrollada (panel LLMs, test-llm, integración LangChain).
- **Fase 3 — RAG y base vectorial:** ✅ Desarrollada (ingesta, ChromaDB, búsqueda semántica, citas, rag/query, upload, reindex).
- **Fase 4 — Agente ReAct y herramientas:** ✅ Desarrollada (conversación multiturno, RAG + calculadora + system_info, API conversaciones, feedback de estado/SSE).
- **Fase 5 — APIs y fuentes estructuradas:** Pendiente.
- **Fase 6 — Integración MCP:** Pendiente.
- **Fase 7 — Entregables y perfiles:** Pendiente.
- **Fase 8 — Roles y seguridad:** Parcial (modelo Role y User; falta aplicación en agente, filtrado sensible y auditoría).
- **Fase 9 — Evaluación y métricas:** Pendiente.
- **Fase 10 — Observabilidad y ops:** Pendiente.

---

### Objetivo General

Desarrollar un **agente conversacional basado en modelos de lenguaje** capaz de conectarse a fuentes de información organizacional —tanto estructuradas (bases de datos, ERPs, hojas de cálculo) como no estructuradas (documentos, correos, manuales, minutas)— para responder consultas, generar reportes y asistir en la toma de decisiones operativas y estratégicas dentro de una empresa.

### Objetivos Específicos

#### 1. Ingesta y conexión a fuentes de datos

- Integrar al menos **una fuente estructurada** (base de datos relacional o API de un sistema empresarial) y **una fuente no estructurada** (repositorio de documentos, PDFs, wikis internas).
- Implementar un pipeline de indexación que mantenga el conocimiento actualizado (o cercano a tiempo real).

#### 2. Recuperación aumentada de información (RAG)

- Construir un sistema de recuperación semántica que localice los fragmentos de información más relevantes para cada consulta del usuario.
- Demostrar que el agente **cita sus fuentes** y permite trazabilidad de las respuestas.

#### 3. Razonamiento y uso de herramientas

- Dotar al agente de capacidad para **planificar pasos intermedios** (razonamiento tipo chain-of-thought) y decidir cuándo consultar qué fuente.
- Implementar al menos **2-3 herramientas** (tools) que el agente pueda invocar: por ejemplo, consulta SQL, búsqueda en documentos y cálculo de expresiones regulares o agregación de datos.

#### 4. Interacción conversacional contextual

- Mantener el **contexto de la conversación** a lo largo de múltiples turnos para permitir refinamientos y seguimiento de consultas.
- Manejar ambigüedad: cuando la consulta sea vaga, el agente debe hacer **preguntas aclaratorias** antes de responder.

#### 5. Generación de entregables

- Demostrar que el agente puede generar **resúmenes ejecutivos**, tablas comparativas, gráficas o reportes breves a partir de la información recuperada.
- Adaptar el formato de salida al perfil del usuario (operativo vs. gerencial).

#### 6. Control de acceso y seguridad básica

- Definir un esquema básico de **permisos por rol** que limite qué información puede consultar cada tipo de usuario.
- Garantizar que datos sensibles (credenciales, información financiera) no se expongan en las respuestas.

#### 7. Evaluación y métricas de calidad

- Establecer métricas para evaluar la **precisión** (respuestas correctas vs. alucinaciones), **relevancia** (fuentes citadas pertinentes) y **latencia** (tiempo de respuesta aceptable).
- Definir un conjunto de preguntas de prueba (benchmark) para validar el desempeño del agente.

### Requisitos Funcionales

#### RF-01. Conversación multiturno con memoria de contexto

- El usuario puede mantener una conversación continua; el agente recuerda lo dicho en turnos anteriores dentro de la misma sesión.
- El agente utiliza **skills de gestión de contexto** para decidir qué información retener, resumir o descartar a lo largo de la conversación.

#### RF-02. Recuperación de información no estructurada (RAG)

- El agente consulta una **base de datos vectorial propia** para buscar semánticamente en documentos, manuales, minutas, correos y otros contenidos no estructurados.
- Cada respuesta basada en RAG debe incluir **referencias a las fuentes** utilizadas (nombre del documento, sección, página).

#### RF-03. Consulta a fuentes estructuradas

- El agente puede conectarse a **APIs REST** configurables para obtener datos de sistemas empresariales (ERP, CRM, bases de datos relacionales).
- Las conexiones API son configurables desde un panel de administración sin modificar código.
- Soporta consultas parametrizadas: filtros por fecha, producto, área, etc.

#### RF-04. Conexión a servidores MCP (Model Context Protocol)

- La aplicación debe tener su propia base de datos tanto para ingesta como para búsqueda y extracción.
- El agente puede registrar y consumir **servidores MCP** adicionales para acceder a herramientas y datos externos de forma estandarizada.
- Las conexiones MCP son configurables desde un panel de administración sin modificar código.

#### RF-05. Gestión de configuraciones de conexión

- Panel de administración para registrar, editar y eliminar conexiones a:
- Cada conexión debe poder activarse o desactivarse sin eliminarla.

#### RF-06. Catálogo administrable de servidores de modelos de lenguaje

- Panel de administración para registrar, editar y eliminar conexiones a **servidores de modelos de lenguaje**.
- Cada registro incluye: nombre del proveedor, URL del endpoint, API key (almacenada cifrada), modelo por defecto y parámetros configurables (temperatura, tokens máximos, etc.).
- Compatible al menos con los siguientes proveedores:
- El administrador puede **activar o desactivar** cada conexión sin eliminarla y designar un modelo por defecto para el agente.
- La integración se realiza a través de la interfaz unificada de **LangChain** (`ChatOpenAI`, `ChatAnthropic`, `ChatGoogleGenerativeAI`, `ChatGroq`, `ChatOllama`), permitiendo intercambiar proveedores sin modificar la lógica del agente.

#### RF-07. Orquestación de herramientas (Tools / Skills)

- El agente decide de forma autónoma **qué herramientas invocar** y en qué orden, según la consulta del usuario.
- Las herramientas disponibles incluyen: búsqueda vectorial, consulta SQL, llamadas a APIs REST, invocación de herramientas MCP, cálculos y agregaciones.
- El flujo de orquestación se basa en el **agente ReAct pre-construido** de `langgraph.prebuilt`, que implementa un grafo de estados con ciclo automático de razonamiento → invocación de herramienta → observación, permitiendo iteraciones hasta obtener la respuesta final.

#### RF-08. Generación de entregables

- El agente genera resúmenes ejecutivos, tablas comparativas y reportes breves a partir de la información recuperada.
- El formato de salida se adapta al perfil del usuario (operativo vs. gerencial).

#### RF-09. Control de acceso por roles

- Diferentes roles de usuario (administrador, analista, operador) con permisos diferenciados sobre qué fuentes y datos puede consultar cada uno.
- Los datos sensibles se filtran antes de incluirse en la respuesta.

#### RF-10. Ingesta y actualización de documentos

- Interfaz para cargar documentos (PDF, Word, texto plano, CSV) que se procesan, fragmentan e indexan automáticamente en la base de datos vectorial.
- Soporte para reindexación periódica o bajo demanda.

### Requisitos No Funcionales

#### RNF-01. Stack tecnológico

- **Lenguaje:** Python 3.11+
- **Framework web:** Django (API REST con Django REST Framework)
- **Orquestación de agentes:** LangChain + LangGraph, utilizando el **agente pre-construido ReAct** de `langgraph.prebuilt` como base del ciclo razonamiento-acción-observación. Este agente implementa el patrón ReAct (Reasoning + Acting) que alterna entre pensar y ejecutar herramientas de forma iterativa hasta resolver la consulta del usuario
- **Base de datos vectorial:** Instancia propia (ChromaDB, Qdrant o Weaviate) dedicada al proyecto para almacenamiento y búsqueda semántica de información no estructurada
- **Proveedores de LLM soportados:** OpenAI, Anthropic, Google Gemini, Groq y Ollama, gestionados desde un catálogo administrable con integración unificada vía LangChain
- **Base de datos relacional:** MariaDB para datos de configuración, usuarios, historial de conversaciones y logs

#### RNF-02. Arquitectura modular y extensible

- Arquitectura basada en **componentes desacoplados**: módulo de conversación, módulo RAG, módulo de herramientas, módulo de conexiones.
- Nuevas fuentes de datos, APIs o servidores MCP deben poder agregarse **sin modificar el núcleo** del agente.
- Las skills de contexto se implementan como nodos reutilizables dentro del grafo de LangGraph.

#### RNF-03. Rendimiento

- Tiempo de respuesta promedio inferior a **10 segundos** para consultas simples (RAG o API única).
- Tiempo de respuesta inferior a **30 segundos** para consultas complejas que requieran múltiples herramientas.
- La base de datos vectorial debe soportar al menos **100,000 fragmentos** indexados sin degradación perceptible.
- Mientras está procesando preparando la respuesta debe mostrar en pantalla algo que informe al usuario el estado del proceso.

#### RNF-04. Seguridad

- Autenticación de usuarios mediante tokens JWT o sesiones Django.
- Las credenciales de conexión a APIs, MCPs y base de datos vectorial se almacenan **cifradas** en la base de datos.
- Todas las comunicaciones se realizan sobre HTTPS/TLS, salvo que en algunos casos se indique explícitamente que será por HTTP.
- Logs de auditoría para cada consulta realizada por el agente.

#### RNF-05. Configurabilidad

- Las conexiones a APIs REST, servidores MCP y la base de datos vectorial se gestionan desde la **interfaz de administración de Django** o un panel dedicado.
- Los parámetros del modelo de lenguaje (temperatura, modelo, tokens máximos) son configurables por entorno.
- Las skills y herramientas disponibles se pueden habilitar o deshabilitar por rol de usuario.

#### RNF-06. Escalabilidad

- El diseño permite escalar horizontalmente los workers de procesamiento (Celery o similar) para ingesta de documentos y consultas concurrentes.
- La base de datos vectorial puede desplegarse de forma independiente al servidor de aplicación.

#### RNF-07. Observabilidad

- Logging estructurado de cada paso del agente: qué herramientas invocó, qué fuentes consultó, tiempos parciales.
- Integración con LangSmith o similar para trazabilidad y depuración de cadenas y grafos de LangChain/LangGraph.

#### RNF-08. Mantenibilidad y documentación

- Código organizado siguiendo las convenciones de Django (apps, models, views, serializers).
- Documentación de API con OpenAPI/Swagger.
- README con instrucciones de despliegue y configuración de cada componente.

