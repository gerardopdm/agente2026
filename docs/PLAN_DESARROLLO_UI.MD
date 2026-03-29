# Plan de desarrollo por fases — Interfaz de usuario (UI)

Plan de desarrollo de la interfaz de usuario del Agente LLM 2026. Cada fase define entregables de UI y los **requisitos del backend/PRD** (según [PRD.MD](PRD.MD)) que deben estar disponibles y a los que responde la funcionalidad construida.

**Referencias:**

- [PRD.MD](PRD.MD) — Requisitos funcionales (RF-01 a RF-10), no funcionales (RNF-01 a RNF-08) y Objetivos 1–7.
- [PRD_ui.MD](PRD_ui.MD) — Especificación de la interfaz (área de conversación, gestión RAG, Markdown, gráficas).
- [PLAN_DESARROLLO_FASES.MD](PLAN_DESARROLLO_FASES.MD) — Plan de fases del backend (Fases 1–10).

**Convención:** En cada fase se indica **Requisitos backend/PRD** con los identificadores del PRD (Objetivo 1–7, RF-xx, RNF-xx) que habilitan o soportan esa fase de UI, y la fase del plan de backend que los cubre cuando aplica.

---

## Resumen de fases UI

| Fase | Nombre breve                 | Entregable principal de la UI                    | Requisitos backend/PRD (PRD.MD)                                                                                                                                 |
| ---- | ---------------------------- | ------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1    | Fundamentos y autenticación  | App frontend, login, layout base, rutas protegidas | RNF-01, RNF-04, RNF-08 (parte). Backend: Fase 1.                                                                                                                 |
| 2    | Shell y chat de prueba       | Sidebar, pantalla chat simple, test LLM          | RF-06, RNF-05. Backend: Fase 2.                                                                                                                                  |
| 3    | Gestión RAG (documentos)     | Pantalla Documentos: lista, subir, reindexar, eliminar | Objetivo 1, RF-02, RF-10. Backend: Fase 3.                                                                                                                    |
| 4    | Conversación completa y feedback | Conversaciones, mensajes multiturno, indicador de estado | RF-01, RF-07, RNF-03. Backend: Fase 4.                                                                                                                    |
| 5    | Markdown, tablas y fuentes   | Renderizado Markdown completo, bloque Fuentes    | Objetivo 2, RF-02. Refina presentación (backend Fase 3/4).                                                                                                       |
| 6    | Entregables y gráficas       | Bloque gráficas en mensajes, perfil usuario       | Objetivo 5, RF-08. Backend: Fase 7.                                                                                                                              |
| 7    | Roles y navegación           | Sidebar/rutas por rol, Mi cuenta                 | Objetivo 6, RF-09, RNF-04. Backend: Fase 8.                                                                                                                      |
| 8    | Robustez y experiencia       | Empty states, errores, responsive, estados ingesta | RNF-03, RNF-06. Backend: Fase 10.                                                                                                                                |

---

## Fase 1 — Fundamentos y autenticación

**Objetivo:** Aplicación frontend operativa con diseño base, pantalla de login y layout protegido por autenticación, para poder construir el resto de pantallas sobre una base estable.

**Entregables:**

- Estructura del proyecto frontend (carpetas, rutas, build).
- Integración del design system (tipografía Inter, paleta slate/sky, variables CSS o Tailwind).
- Pantalla de login: formulario (usuario/contraseña), llamada a `POST /auth/login`, almacenamiento de token y manejo de errores.
- Layout base: sidebar (colapsable en móvil), área de contenido principal, cabecera con usuario y cerrar sesión.
- Rutas protegidas: verificación de token (o `GET /auth/me`); redirección a login si no hay sesión.
- Consumo de endpoints: `POST /auth/login`, `POST /auth/refresh` (si aplica), `GET /auth/me`.

**Requisitos backend/PRD:** RNF-01 (stack), RNF-04 (autenticación JWT o sesiones), RNF-08 (parte: API documentada). **Backend: Fase 1.**

**Criterio de prueba:**

- Acceder a la app sin token → redirección a login.
- Login correcto → redirección al área principal y sidebar visible.
- Login incorrecto → mensaje de error claro.
- Cerrar sesión → token eliminado y vuelta a login.

**Duración estimada:** 1–1,5 semanas.

---

## Fase 2 — Shell y chat de prueba

**Objetivo:** Navegación con sidebar y pantalla de chat simple que permita enviar un mensaje al LLM (endpoint de prueba) y ver la respuesta, validando conectividad sin agente ni conversaciones.

**Entregables:**

- Sidebar con ítem **Chat** (o “Asistente”) activo.
- Pantalla de chat: área de mensajes (lista usuario/asistente), caja de entrada (textarea + botón enviar).
- Consumo del endpoint de prueba de LLM (ej. `POST /api/chat/test-llm`): envío de mensaje y visualización de respuesta en texto plano o Markdown básico.
- Diferenciación visual entre mensaje de usuario y respuesta del modelo (alineado con design system).

**Requisitos backend/PRD:** RF-06 (catálogo administrable de LLMs), RNF-05 (configurabilidad). **Backend: Fase 2.**

**Criterio de prueba:**

- Enviar un mensaje y recibir respuesta del modelo configurado.
- Ver que la respuesta aparece en el área de mensajes con estilo correcto.
- Sin persistencia de conversación aún (cada recarga puede ser sesión nueva).

**Duración estimada:** 1 semana.

---

## Fase 3 — Gestión RAG (documentos)

**Objetivo:** Pantalla “Documentos” (o “Base de conocimiento”) para listar documentos indexados, subir nuevos, reindexar y eliminar, con filtros y búsqueda.

**Entregables:**

- Ítem **Documentos** en la sidebar (visibilidad según permisos; en esta fase puede mostrarse a todos si el backend aún no filtra por rol).
- Lista de documentos: tabla o cards con nombre, tipo (PDF, Word, CSV, etc.), fecha de carga, estado (En cola, Indexando, Listo, Error) con iconos/colores (amber, emerald, red).
- Acciones por documento: Reindexar, Eliminar (Eliminar con modal de confirmación).
- Flujo de subida: zona drag & drop + selector de archivos; formatos permitidos visibles; tras subir, documento en lista con estado actualizado (polling o similar hasta Listo/Error).
- Filtros por estado y tipo de archivo; búsqueda por nombre.
- Consumo de APIs de listado de documentos, subida, reindexación y eliminación (endpoints que exponga el backend de RAG).

**Requisitos backend/PRD:** Objetivo 1 (fuente no estructurada, ingesta), RF-02 (RAG), RF-10 (ingesta y actualización de documentos). **Backend: Fase 3.**

**Criterio de prueba:**

- Subir un documento y verlo en la lista con estado “Indexando” y luego “Listo” (o “Error” si falla).
- Reindexar un documento y ver actualización de estado.
- Eliminar un documento tras confirmar en el modal y ver que desaparece de la lista.
- Filtrar y buscar documentos por nombre.

**Duración estimada:** 1,5–2 semanas.

---

## Fase 4 — Conversación completa y feedback

**Objetivo:** Conversaciones persistentes (crear, listar, abrir), mensajes multiturno y indicador de estado mientras el agente procesa (SSE o polling), consumiendo la API de conversación del backend.

**Entregables:**

- Lista de conversaciones: selector o lista colapsable para crear nueva conversación y abrir existentes.
- API de conversación: `POST /api/conversations` (crear), `GET /api/conversations` (listar), `POST /api/conversations/{id}/messages` (enviar mensaje).
- Área de mensajes por conversación: historial de mensajes (usuario/asistente) con scroll; caja de entrada para nuevo mensaje.
- Envío de mensaje: llamada al backend; mientras se procesa, indicador de estado con mensajes rotativos (ej. “Buscando en documentos…”, “Calculando…”, “Generando respuesta…”) vía SSE o polling según ofrezca el backend.
- Respuesta del agente mostrada en el hilo; contenido en texto/Markdown básico (refinamiento en Fase 5).
- Inclusión de citas/fuentes en la respuesta si el backend las envía (bloque “Fuentes utilizadas” con documento, sección/página).

**Requisitos backend/PRD:** RF-01 (conversación multiturno con memoria de contexto), RF-07 (orquestación de herramientas), RNF-03 (mostrar en pantalla el estado del proceso). **Backend: Fase 4.**

**Criterio de prueba:**

- Crear una nueva conversación y enviar varios mensajes; ver que el agente responde y el historial se mantiene.
- Durante la espera de respuesta, ver el indicador de estado cambiando.
- Abrir una conversación existente y ver el historial completo.
- Si la respuesta usa RAG, ver bloque de fuentes citadas.

**Duración estimada:** 2–2,5 semanas.

---

## Fase 5 — Markdown, tablas y fuentes

**Objetivo:** Renderizado completo de Markdown en las respuestas del agente (párrafos, listas, negritas, código, tablas) y bloque claro de “Fuentes utilizadas”, con estilos del design system y sanitización de HTML.

**Entregables:**

- Librería de Markdown a HTML con soporte de tablas (ej. `marked`, `markdown-it` con extensión de tablas, o equivalente en el stack elegido).
- Estilos para tablas: cabecera con fondo slate-100 o sky-50, bordes slate-200, filas alternadas; contenedor con `overflow-x: auto` para tablas anchas.
- Estilos para bloques de código: fuente monoespaciada, fondo slate-100, bordes redondeados.
- Sanitización del HTML generado (evitar scripts e iframes).
- Bloque “Fuentes utilizadas” en cada mensaje del agente cuando existan citas: documento, sección/página, enlace o identificador; diseño tipo card o lista compacta.

**Requisitos backend/PRD:** Objetivo 2 (RAG y citas), RF-02 (referencias a fuentes en respuestas). Presentación sobre datos que ya expone el backend en Fase 3/4.

**Criterio de prueba:**

- Respuesta con Markdown (listas, negritas, tabla) se ve correctamente formateada.
- Tabla grande hace scroll horizontal en móvil sin romper el layout.
- Respuesta con fuentes RAG muestra el bloque “Fuentes utilizadas” con la información recibida del backend.
- No se ejecuta código inyectado (sanitización verificada).

**Duración estimada:** 1 semana.

---

## Fase 6 — Entregables y gráficas

**Objetivo:** Mostrar en el mensaje del agente bloques de gráficas (a partir de datos estructurados o imagen enviados por el backend) y, si aplica, reflejar el perfil de usuario (operativo/gerencial) en la UI.

**Entregables:**

- Detección en la respuesta del agente de bloques de tipo “gráfica” (ej. JSON con `type: "chart"`, `chartType`, `data`).
- Renderizado de gráficas en el frontend (Chart.js, Apache ECharts o similar) con colores de la paleta (sky, slate) y opción de tooltips/leyenda.
- Fallback: si el backend envía una imagen (PNG) de la gráfica, mostrarla en el mismo bloque con `alt` descriptivo.
- Opcional: selector o vista de perfil de usuario (operativo/gerencial) si el backend expone ese dato y permite cambiarlo desde la API.
- Card o contenedor con título para cada gráfica dentro del mensaje; varias gráficas en grid o secuencia.

**Requisitos backend/PRD:** Objetivo 5 (generación de entregables), RF-08 (resúmenes ejecutivos, tablas comparativas, reportes; formato por perfil). **Backend: Fase 7.**

**Criterio de prueba:**

- Pregunta que genere una respuesta con gráfica (datos JSON) → se muestra la gráfica correcta en el mensaje.
- Si el backend envía imagen de gráfica → se muestra la imagen.
- Colores y accesibilidad (contraste) alineados con el design system.

**Duración estimada:** 1,5–2 semanas.

---

## Fase 7 — Roles y navegación

**Objetivo:** Mostrar u ocultar ítems de la sidebar y rutas según el rol del usuario (administrador, analista, operador), y opcional pantalla “Mi cuenta” o perfil.

**Entregables:**

- Uso del rol (o permisos) devuelto por el backend (ej. en `GET /auth/me` o endpoint de perfil) para decidir qué ítems del menú mostrar.
- “Documentos” visible solo si el usuario tiene permiso para gestionar RAG (ej. analista, administrador).
- Protección de rutas en el frontend: acceso directo a “Documentos” sin permiso → redirección o mensaje apropiado.
- Opcional: pantalla “Mi cuenta” o “Configuración” con datos de usuario y preferencias (ej. perfil operativo/gerencial si se gestiona desde la UI).
- Consumo de permisos/rol desde API para mantener coherencia con el backend (RF-09, auditoría RNF-04).

**Requisitos backend/PRD:** Objetivo 6 (control de acceso), RF-09 (roles y permisos diferenciados), RNF-04 (auditoría). **Backend: Fase 8.**

**Criterio de prueba:**

- Usuario con rol que no puede gestionar RAG no ve “Documentos” en la sidebar; usuario con permiso sí.
- Acceso directo por URL a “Documentos” sin permiso → comportamiento controlado (redirect o 403).
- Cambio de rol en backend se refleja en la UI tras refrescar o re-login.

**Duración estimada:** 1 semana.

---

## Fase 8 — Robustez y experiencia

**Objetivo:** Empty states, manejo de errores claro, diseño responsive y accesibilidad básica; estados de ingesta en tiempo (casi) real cuando la ingesta es asíncrona.

**Entregables:**

- Empty states: “Aún no hay conversaciones” / “Aún no hay documentos” con CTA (Nueva conversación, Subir documento).
- Mensajes de error claros (ej. “No se pudo indexar el documento: formato no soportado”) y acciones posibles (reintentar, eliminar).
- Responsive: sidebar colapsable a menú hamburguesa en móvil; lista de conversaciones en drawer o colapsable; tabla de documentos en cards apiladas o scroll horizontal.
- Accesibilidad: contraste según WCAG, encabezados jerárquicos, labels en formularios, mensajes de estado anunciables por lectores de pantalla.
- Estados de ingesta: cuando el backend use cola de trabajos (Celery o similar), la lista de documentos muestra “En cola” e “Indexando” y se actualiza por polling o WebSocket hasta “Listo” o “Error”.

**Requisitos backend/PRD:** RNF-03 (rendimiento y feedback al usuario), RNF-06 (ingesta asíncrona, workers). **Backend: Fase 10.**

**Criterio de prueba:**

- Pantallas vacías muestran mensaje y CTA adecuados.
- Errores de red o de API muestran mensaje útil y opción de reintentar cuando aplique.
- Uso en viewport móvil: navegación y listas usables.
- Subir documento en backend con ingesta async: la UI muestra “En cola”/“Indexando” y pasa a “Listo” sin recargar manualmente (o con refresh suave).

**Duración estimada:** 1,5–2 semanas.

---

## Orden de dependencias (UI y backend)

```mermaid
flowchart TD
  subgraph backend [Backend]
    B1[Fase 1 Auth]
    B2[Fase 2 LLMs]
    B3[Fase 3 RAG]
    B4[Fase 4 Agente]
    B7[Fase 7 Entregables]
    B8[Fase 8 Roles]
    B10[Fase 10 Ops]
  end
  subgraph ui [UI]
    U1[UI F1 Login]
    U2[UI F2 Chat prueba]
    U3[UI F3 Documentos]
    U4[UI F4 Conversacion]
    U5[UI F5 Markdown fuentes]
    U6[UI F6 Graficas]
    U7[UI F7 Roles]
    U8[UI F8 Robustez]
  end
  B1 --> U1
  U1 --> U2
  B2 --> U2
  B3 --> U3
  B4 --> U4
  B4 --> U5
  B7 --> U6
  B8 --> U7
  B10 --> U8
  U2 --> U4
  U4 --> U5
  U5 --> U6
  U3 --> U7
  U4 --> U7
```

---

## Paneles de administración (opcional)

Si se decide implementar en la UI (en lugar de solo Django admin) los paneles para gestionar conexiones:

- **Catálogo de LLMs:** CRUD, activar/desactivar, marcar por defecto → **RF-06**, **RNF-05**. Depende Backend Fase 2.
- **Conexiones API:** CRUD, activar/desactivar → **RF-03**, **RF-05**. Depende Backend Fase 5.
- **Servidores MCP:** CRUD, activar/desactivar → **RF-04**, **RF-05**. Depende Backend Fase 6.

Cada panel sería una fase o sub-fase adicional de UI, con su criterio de prueba y mapeo a los RF/RNF indicados.

---

## Referencias

- [PRD.MD](PRD.MD) — Requisitos funcionales y no funcionales del producto.
- [PRD_ui.MD](PRD_ui.MD) — Especificación de la interfaz de usuario.
- [PLAN_DESARROLLO_FASES.MD](PLAN_DESARROLLO_FASES.MD) — Plan de desarrollo del backend por fases.
- Design system: `.agent/skills/design_system/` — Tipografía, paleta y componentes reutilizables.
