# PRD — Interfaz de usuario (UI/UX)

Documento de requisitos de producto para la interfaz de usuario del Agente LLM 2026. Complementa el [PRD](PRD.MD) y el [Plan de desarrollo por fases](PLAN_DESARROLLO_FASES.MD).

---

## 1. Objetivo de la interfaz

- **Área de conversación:** permitir al usuario final chatear con el agente, ver respuestas con Markdown (incluidas tablas), fuentes citadas y gráficas cuando sea necesario, con acceso a recursos y herramientas según su rol.
- **Área de gestión RAG:** permitir la gestión de la ingesta (cargar, actualizar, eliminar documentos) en una sección separada, con visibilidad del estado de cada documento.

La interfaz debe ser capaz de renderizar texto en Markdown (incluyendo tablas) y de mostrar gráficas generadas a partir de la conversación cuando el agente lo considere necesario.

---

## 2. Arquitectura de la aplicación

Dos zonas claramente diferenciadas:

| Área | Usuarios objetivo | Propósito |
|------|-------------------|-----------|
| **Área de conversación** | Todos los roles (operador, analista, administrador) | Chatear con el agente, ver respuestas, fuentes, gráficas y entregables. Acceso a recursos/herramientas según rol. |
| **Área de gestión RAG** | Quien tenga permiso (ej. analista, administrador) | Cargar, actualizar y eliminar documentos; ver estado de ingesta e indexación. |

**Navegación:** sidebar fija (alineada con el design system del proyecto) con ítems:

- **Chat** (o “Asistente”) → Área de conversación.
- **Documentos** (o “Base de conocimiento”) → Gestión RAG (visible solo si el usuario tiene permiso).
- Opcional: **Configuración** / **Mi cuenta** (perfil, preferencias de formato).

La visibilidad de ítems del menú depende del rol (RBAC); solo quien pueda gestionar RAG ve “Documentos”.

---

## 3. Área de conversación (usuario final)

### 3.1 Objetivos de UX

- Conversación clara y con contexto.
- Transparencia sobre qué herramientas/fuentes se usan (según permisos).
- Respuestas ricas: Markdown, tablas y gráficas cuando el agente lo proponga.
- Feedback de estado mientras el agente procesa (alineado con RNF-03).

### 3.2 Layout

- **Sidebar izquierda:** logo, “Chat”, “Documentos” (si aplica), usuario y cerrar sesión.
- **Zona central:**
  - **Lista de conversaciones** (selector o lista colapsable) para abrir conversaciones anteriores o crear una nueva.
  - **Área de mensajes:** scroll vertical; mensajes de usuario y asistente diferenciados (ej. usuario a la derecha con estilo sky suave, asistente a la izquierda con fondo slate).
  - **Caja de entrada** fija abajo: textarea multilínea + botón enviar; opcional “Adjuntar” si en el futuro se soporta envío de archivos en el chat.

### 3.3 Contenido de cada mensaje del agente

Cada respuesta del asistente puede incluir:

1. **Texto en Markdown**
   - Párrafos, listas, negritas, cursivas, enlaces.
   - **Tablas:** renderizado como tabla HTML/CSS a partir de Markdown (columnas alineadas, cabecera destacada, filas alternadas para legibilidad). Tablas grandes con scroll horizontal en móvil.

2. **Citas / fuentes**
   - Bloque claro “Fuentes utilizadas” con: documento, sección o página (si aplica), y enlace o identificador para abrir el fragmento. Diseño tipo “card” o lista compacta para no romper el flujo de lectura.

3. **Gráficas**
   - Cuando el agente decida que la respuesta se entiende mejor con una gráfica (p. ej. “resumen ejecutivo con gráfica de ventas”), el backend puede enviar:
     - **Opción A:** Descripción + datos estructurados (ej. JSON: tipo de gráfica, ejes, series) y el frontend las dibuja (Chart.js, Apache ECharts, etc.).
     - **Opción B:** Imagen generada en backend (si se dispone de generación de imágenes) y el frontend solo la muestra.
   - En la UI: un bloque “Gráfica” dentro del mensaje (card con título opcional), con leyenda y tooltips si es interactiva. Si hay varias, mostrarlas en grid o secuencia.

4. **Estado mientras procesa**
   - Mientras llega la respuesta (SSE o polling): indicador de “pensando” o “ejecutando herramientas” con mensajes cortos rotativos, p. ej. “Buscando en documentos…”, “Consultando datos…”, “Generando respuesta…”. Cumple RNF-03 y reduce la sensación de espera.

### 3.4 Acceso a recursos y herramientas

- El usuario **no elige manualmente** la herramienta: el agente y el backend limitan por rol qué tools puede usar.
- La UI puede:
  - Mostrar en las **fuentes** qué se usó (RAG, API X, etc.) sin un “panel de herramientas”.
  - Opcional: en un menú “Más” o “Detalles” del mensaje, un desplegable “Herramientas usadas en esta respuesta” (nombre de tool + resumen breve) para usuarios avanzados.
- Los “recursos disponibles” se traducen en **qué ve el usuario en las respuestas** (documentos citados, datos de APIs, etc.) y en no mostrar opciones que su rol no puede usar. No se requiere un catálogo de tools en pantalla principal.

---

## 4. Área de gestión RAG (ingesta y documentos)

### 4.1 Objetivo

- Subir nuevos documentos.
- Ver qué está indexado (lista con nombre, tipo, fecha, estado).
- Actualizar (reindexar) o eliminar documentos.
- Claridad del estado de cada documento (en cola, indexando, listo, error).

### 4.2 Pantalla “Documentos” (lista)

- **Vista principal:** tabla o lista tipo card (design system: cards con hover) con:
  - Nombre del documento.
  - Tipo (PDF, Word, CSV, etc.).
  - Fecha de carga.
  - Estado: “En cola”, “Indexando”, “Listo”, “Error” (icono/color: amber pendiente, emerald listo, red error).
  - Acciones: “Reindexar”, “Eliminar” (con confirmación en modal).
- **Filtros:** por estado, por tipo de archivo, por rango de fechas.
- **Búsqueda** por nombre.
- Botón destacado: **“Subir documentos”** o “Añadir documento” que abre el flujo de carga.

### 4.3 Subir / actualizar documentos

- **Subir:** zona de drag & drop + selector de archivos; formatos permitidos visibles (PDF, Word, texto, CSV). Tras subir, el documento aparece en la lista en estado “En cola” o “Indexando” y se actualiza por polling o WebSocket hasta “Listo” o “Error”.
- **Actualizar:** desde la fila/card, acción “Reindexar” para volver a fragmentar e indexar el mismo documento (útil cuando el archivo cambió en origen). Mismo flujo de estados.
- **Eliminar:** acción “Eliminar” → modal de confirmación (“Se eliminará del índice y ya no se usará en las búsquedas”) → confirmar. Opcional en backend: borrar también el archivo almacenado o solo el índice.

### 4.4 Detalle de documento (opcional)

- Al hacer clic en un documento: panel lateral o página de detalle con: nombre, tipo, tamaño, fecha de carga, última reindexación, estado, número de fragmentos (si el API lo expone). Desde ahí: Reindexar y Eliminar.

---

## 5. Renderizado Markdown y tablas

- Usar una librería de Markdown a HTML que soporte **tablas** (p. ej. `marked`, `markdown-it` con extensión de tablas, o equivalentes en React/Vue).
- Estilos:
  - Tablas con `border-collapse`, cabecera con fondo `slate-100` o `sky-50`, bordes `slate-200`, filas alternadas para cuerpo.
  - Contenedor de tabla con `overflow-x: auto` para no romper el layout en pantallas pequeñas.
- Sanitizar el HTML generado (evitar scripts e iframes) por seguridad.
- Bloques de código: fuente monoespaciada, fondo `slate-100`, bordes redondeados (`radius-lg` del design system).

---

## 6. Gráficas en la conversación

- **Cuándo:** cuando el agente incluya en la respuesta un “entregable” de tipo gráfica (p. ej. “gráfica de barras de ventas por región”). El backend puede enviar un bloque estructurado, por ejemplo:
  - `{ "type": "chart", "chartType": "bar" | "line" | "pie", "title": "...", "data": { "labels": [...], "datasets": [...] } }`.
- **Dónde:** dentro del mensaje del asistente, como un bloque dedicado (card o contenedor con título).
- **Cómo:** el frontend interpreta ese JSON y renderiza con Chart.js, ECharts o similar; colores alineados con la paleta (sky, slate) y accesibles (contraste, no solo color).
- **Fallback:** si el backend envía solo una imagen (p. ej. PNG), mostrarla dentro del mismo bloque con `alt` descriptivo.

---

## 7. Flujos de usuario (resumen)

1. **Usuario entra** → Login (si no hay sesión) → Redirección al **Chat**.
2. **Chat:** ve conversaciones recientes, abre una o crea nueva; escribe pregunta → ve estado “Buscando… / Calculando…” → recibe respuesta con Markdown, tablas, fuentes y/o gráficas.
3. **Documentos** (si tiene permiso): entra a “Documentos” → ve lista → Sube archivos o Reindexa/Elimina; ve estados en tiempo (casi) real.

---

## 8. Consideraciones UX adicionales

- **Responsive:** en móvil, sidebar colapsable a menú hamburguesa; lista de conversaciones colapsable o en drawer; tabla de documentos en cards apiladas o tabla con scroll horizontal.
- **Accesibilidad:** contraste según WCAG, encabezados jerárquicos en cada vista, labels en formularios, mensajes de estado anunciables por lectores de pantalla.
- **Empty states:** “Aún no hay conversaciones” / “Aún no hay documentos” con CTA claro (Nueva conversación / Subir documento).
- **Errores:** mensajes claros (ej. “No se pudo indexar el documento: formato no soportado”) y acciones posibles (reintentar, eliminar, contactar soporte).

---

## 9. Referencias

- [PRD](PRD.MD) — Requisitos funcionales y no funcionales del producto.
- [Plan de desarrollo por fases](PLAN_DESARROLLO_FASES.MD) — Fases de backend y APIs.
- Design system: `.agent/skills/design_system/` — Tipografía Inter, paleta slate/sky, componentes (sidebar, cards, modales, botones).
