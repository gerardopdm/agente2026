# Especificación de Diseño: Integración MCP parametrizable desde base de datos

## 1. Objetivo

Definir el diseño de integración de servidores MCP (Model Context Protocol) dentro del backend Django, de forma que:

- Los servidores MCP se registren y administren desde la base de datos.
- La solución sea parametrizable y extensible para agregar nuevos MCPs sin modificar el núcleo del agente.
- Se soporten tanto MCPs locales/internos como MCPs externos/remotos.
- El agente pueda descubrir dinámicamente las tools y resources expuestos por cada servidor MCP activo.
- La configuración sea compatible con la evolución prevista en la Fase 6 del proyecto.

Este diseño toma como caso inicial el MCP de ventas que consumirá la API REST ubicada en `api_ventas/`, pero el modelo no debe quedar acoplado a ese caso.

---

## 2. Alcance

Esta especificación cubre:

- El modelo conceptual y lógico de configuración de servidores MCP en la base de datos del backend Django.
- Los parámetros necesarios para soportar múltiples transportes y múltiples servidores.
- El ciclo de vida de conexión, descubrimiento e invocación desde el agente.
- Consideraciones de seguridad, observabilidad y permisos.
- Un ejemplo concreto aplicado al futuro MCP de ventas.

Esta especificación no cubre aún:

- La implementación concreta del servidor MCP.
- El código del cliente MCP en Django.
- El detalle de la interfaz visual del panel de administración.

---

## 3. Principios de diseño

1. **Separación de responsabilidades**
   - El backend Django orquesta conversaciones y herramientas.
   - Cada servidor MCP es un componente independiente.
   - Las APIs o sistemas fuente permanecen desacoplados del agente.

2. **Configuración sobre código**
   - Un nuevo MCP debe poder darse de alta desde la base de datos sin cambios en la lógica central del agente.

3. **Compatibilidad con múltiples tipos de MCP**
   - El sistema debe soportar servidores locales ejecutados por comando y servidores remotos accesibles por URL.

4. **Registro dinámico de capacidades**
   - Las tools y resources no se modelan de forma rígida en el código del agente; se descubren desde cada MCP activo.

5. **Seguridad por defecto**
   - Las credenciales se almacenan cifradas.
   - El acceso a cada MCP debe poder restringirse por rol, usuario o política.

6. **Observabilidad**
   - Toda conexión e invocación relevante debe dejar trazabilidad técnica suficiente para diagnóstico.

---

## 4. Arquitectura objetivo

La arquitectura propuesta es la siguiente:

```text
Usuario -> Frontend -> Backend Django / Agente
                                |
                                v
                        Cliente MCP interno
                                |
                 +--------------+--------------+
                 |                             |
                 v                             v
        MCP local por stdio             MCP remoto por SSE/HTTP
                 |                             |
                 v                             v
          API / sistema origen           API / sistema externo
```

Para el caso de ventas:

```text
Usuario -> Frontend -> Backend Django / Agente
                                |
                                v
                        Cliente MCP interno
                                |
                                v
                      Servidor MCP de ventas
                                |
                                v
                 GET /api/ventas/ y /api/ventas/{id}/
                                |
                                v
                       API FastAPI `api_ventas/`
                                |
                                v
                             SQLite
```

---

## 5. Entidad principal: `MCPConnection`

Se propone una entidad principal llamada `MCPConnection` para representar cada servidor MCP disponible para el sistema.

### 5.1 Responsabilidad

Cada registro define:

- Cómo conectarse a un servidor MCP.
- Qué transporte utiliza.
- Qué credenciales o parámetros requiere.
- Si está activo o no.
- Qué alcance funcional y de seguridad tiene dentro del agente.

### 5.2 Campos recomendados

| Campo | Tipo sugerido | Obligatorio | Descripción |
|---|---|---:|---|
| `id` | UUID / BIGINT | Sí | Identificador interno. |
| `name` | string | Sí | Nombre amigable del servidor MCP. |
| `slug` | string único | Sí | Identificador técnico estable. |
| `description` | text | No | Descripción funcional del MCP. |
| `is_active` | boolean | Sí | Indica si el MCP está habilitado para uso. |
| `transport_type` | enum | Sí | Tipo de transporte: `stdio`, `sse`, `streamable_http` u otro soportado. |
| `connection_config` | JSON | Sí | Configuración técnica del transporte. |
| `credentials_encrypted` | text / JSON cifrado | No | Secretos, tokens, API keys o headers sensibles. |
| `exposed_scope` | enum / string | No | Alcance lógico, por ejemplo `internal`, `external`, `demo`, `prod`. |
| `priority` | integer | No | Orden preferente de carga o visualización. |
| `timeout_seconds` | integer | No | Timeout por defecto para operaciones contra ese MCP. |
| `tool_name_prefix` | string | No | Prefijo opcional para evitar colisiones entre tools. |
| `allowed_roles` | relación / JSON | No | Restricción de roles que pueden usar el MCP. |
| `metadata` | JSON | No | Información adicional libre: tags, entorno, propietario, etc. |
| `last_healthcheck_at` | datetime | No | Última revisión de disponibilidad. |
| `last_healthcheck_status` | enum / string | No | Estado de la última verificación. |
| `created_at` | datetime | Sí | Auditoría. |
| `updated_at` | datetime | Sí | Auditoría. |

### 5.3 Restricciones recomendadas

- `slug` debe ser único.
- `transport_type` debe validarse contra un catálogo controlado.
- `connection_config` debe validarse según el transporte.
- Si `is_active = false`, el agente no debe intentar conectarse ni exponer sus tools.

---

## 6. Configuración parametrizable por transporte

La clave de flexibilidad está en el campo `connection_config`, que debe almacenar la configuración específica del transporte.

### 6.1 Transporte `stdio`

Pensado para MCPs locales o internos, ejecutados como procesos independientes por el propio backend o por el cliente MCP.

**Campos recomendados dentro de `connection_config`:**

```json
{
  "command": "python",
  "args": ["-m", "mcp_ventas"],
  "cwd": "C:/ruta/al/proyecto/mcp_ventas",
  "env": {
    "VENTAS_API_BASE_URL": "http://127.0.0.1:8002",
    "LOG_LEVEL": "INFO"
  }
}
```

**Uso típico:**

- MCP desarrollado dentro del ecosistema del proyecto, pero en carpeta propia.
- Ejemplo: `mcp_ventas/`.

### 6.2 Transporte `sse`

Pensado para MCPs externos o desacoplados en otra máquina/proceso.

**Campos recomendados dentro de `connection_config`:**

```json
{
  "url": "https://mcp.ejemplo.com/sse",
  "headers": {
    "X-Client-Id": "chatbot-interno"
  }
}
```

**Uso típico:**

- MCP corporativo compartido por varios sistemas.
- MCP hospedado por un proveedor externo.

### 6.3 Transporte `streamable_http`

Puede reservarse para evolución futura si se decide soportar variantes adicionales del protocolo o servidores MCP con transporte HTTP especializado.

### 6.4 Validación por tipo

La validación debe ser dependiente del transporte:

- Si `transport_type = stdio`, `command` es obligatorio.
- Si `transport_type = sse`, `url` es obligatorio.
- Los headers o variables sensibles no deben almacenarse en claro si contienen secretos.

---

## 7. Catálogo de estado y operación del MCP

Además del registro base, es útil modelar un estado operativo.

### 7.1 Estados recomendados

- `inactive`: configurado pero deshabilitado.
- `ready`: habilitado y validado.
- `error`: habilitado pero con fallo de conexión o descubrimiento.
- `unknown`: aún no se ha validado.

### 7.2 Healthcheck

Se recomienda una verificación periódica o bajo demanda que:

- Intente establecer conexión con el MCP.
- Liste sus tools y resources.
- Registre resultado y error técnico si existe.

Esto permite al administrador saber si una definición en BD sigue siendo utilizable.

---

## 8. Descubrimiento dinámico de tools y resources

El backend Django no debe tener definidas manualmente las tools de cada MCP. En su lugar, debe:

1. Cargar todas las `MCPConnection` activas.
2. Inicializar un cliente MCP por cada conexión activa.
3. Descubrir las tools y resources publicadas por cada servidor.
4. Registrar dichas capacidades en el agente durante la inicialización de la sesión o del grafo.

### 8.1 Información mínima a conservar por tool

Para cada tool descubierta, el sistema debería conservar al menos:

- `server_slug`
- `tool_name`
- `display_name`
- `description`
- `input_schema`
- `raw_metadata`

### 8.2 Colisiones de nombres

Dos MCPs distintos pueden exponer una tool con el mismo nombre. Para evitar ambigüedad se recomienda:

- Usar un nombre interno compuesto: `server_slug.tool_name`
- Permitir un `tool_name_prefix` configurable en `MCPConnection`

**Ejemplo:**

- `ventas.listar_ventas`
- `filesystem.read_file`

---

## 9. Flujo de uso desde el agente

### 9.1 Inicialización

1. El backend carga todas las conexiones MCP activas permitidas para el usuario/rol actual.
2. Crea los clientes MCP necesarios.
3. Descubre tools y resources.
4. Inyecta esas capacidades en la capa de orquestación del agente.

### 9.2 Selección de tool

Cuando el LLM decide usar una herramienta:

1. El agente resuelve a qué `MCPConnection` pertenece la tool.
2. Valida permisos.
3. Ejecuta la llamada mediante el cliente MCP correspondiente.
4. Recibe la respuesta estructurada.
5. La integra en el contexto de la conversación.

### 9.3 Manejo de errores

Deben contemplarse al menos:

- MCP no disponible.
- Tool no encontrada.
- Timeout.
- Error de autenticación contra el MCP.
- Error propagado por el sistema fuente detrás del MCP.

El agente debe recibir un error usable y no un stacktrace técnico bruto.

---

## 10. Seguridad

### 10.1 Credenciales

Las credenciales deben almacenarse cifradas en la base de datos, por ejemplo:

- API keys para MCPs externos.
- Tokens Bearer.
- Headers sensibles.
- Secretos necesarios para inicializar procesos.

### 10.2 Permisos

Se recomienda que `MCPConnection` se vincule a políticas de acceso:

- Por rol.
- Por usuario.
- Por entorno.
- Por tipo de tool si se requiere granularidad mayor más adelante.

### 10.3 Aislamiento

Un MCP externo no debe implicar confianza automática. Deben considerarse:

- Timeouts.
- Allowlist de hosts.
- Control de qué MCPs están disponibles en cada entorno.
- Registro de auditoría de invocaciones.

---

## 11. Observabilidad y auditoría

Se recomienda registrar:

- Apertura/cierre de conexión MCP.
- Resultado de discovery.
- Invocación de tools.
- Duración.
- Éxito o error.
- Usuario y conversación que originaron la llamada.

### 11.1 Registro sugerido de invocación

Aunque no es obligatorio en la primera iteración, puede considerarse una entidad como `MCPInvocationLog` con:

- `mcp_connection_id`
- `conversation_id`
- `user_id`
- `tool_name`
- `request_payload`
- `response_summary`
- `status`
- `duration_ms`
- `created_at`

---

## 12. Ejemplo de definición en base de datos: MCP de ventas

### 12.1 Caso funcional

Servidor MCP independiente en carpeta propia, por ejemplo `mcp_ventas/`, consumido por el chatbot y responsable de llamar a la API ubicada en `api_ventas/`.

### 12.2 Ejemplo conceptual del registro `MCPConnection`

| Campo | Valor de ejemplo |
|---|---|
| `name` | `MCP Ventas Demo` |
| `slug` | `ventas-demo` |
| `is_active` | `true` |
| `transport_type` | `stdio` |
| `tool_name_prefix` | `ventas` |
| `timeout_seconds` | `20` |
| `description` | `Servidor MCP para consultar resumen y detalle de ventas simuladas` |

### 12.3 Ejemplo de `connection_config`

```json
{
  "command": "python",
  "args": ["-m", "mcp_ventas"],
  "cwd": "C:/Users/gperez/OneDrive/Documentos/Gerardo/ML/agente2026/mcp_ventas",
  "env": {
    "VENTAS_API_BASE_URL": "http://127.0.0.1:8002",
    "LOG_LEVEL": "INFO"
  }
}
```

### 12.4 Tools esperadas

- `listar_ventas`
- `obtener_detalle_venta`

Internamente, esas tools llamarían a:

- `GET /api/ventas/`
- `GET /api/ventas/{id}/`

---

## 13. Ejemplo de definición en base de datos: MCP externo

### 13.1 Caso funcional

Servidor MCP hospedado fuera del proyecto y consumido por Django mediante URL.

### 13.2 Ejemplo conceptual del registro `MCPConnection`

| Campo | Valor de ejemplo |
|---|---|
| `name` | `MCP FileSystem Corporativo` |
| `slug` | `filesystem-corp` |
| `is_active` | `true` |
| `transport_type` | `sse` |
| `tool_name_prefix` | `fs` |
| `timeout_seconds` | `15` |
| `description` | `MCP remoto para acceso controlado a documentos corporativos` |

### 13.3 Ejemplo de `connection_config`

```json
{
  "url": "https://mcp.corporativo.local/sse",
  "headers": {
    "X-Client-Id": "agente2026"
  }
}
```

Las credenciales reales, si existen, deben ir en `credentials_encrypted` y combinarse en tiempo de ejecución.

---

## 14. Recomendación de modelado complementario

Aunque `MCPConnection` es la entidad central, se recomienda contemplar estas extensiones:

### 14.1 `MCPConnectionPermission`

Para mapear qué roles o usuarios pueden usar qué MCP.

Campos sugeridos:

- `mcp_connection`
- `role`
- `is_allowed`

### 14.2 `MCPDiscoveredToolCache`

Para cachear el discovery de tools y no depender de resolver todo en cada petición.

Campos sugeridos:

- `mcp_connection`
- `tool_name`
- `description`
- `input_schema`
- `last_synced_at`
- `is_active`

### 14.3 `MCPInvocationLog`

Para auditoría operativa y trazabilidad.

---

## 15. Reglas funcionales recomendadas

1. Solo los MCPs con `is_active = true` pueden cargarse en el agente.
2. Si un MCP falla en discovery, no debe bloquear al resto.
3. Si una tool está registrada en caché pero el MCP ya no la expone, debe marcarse como inactiva.
4. Los secretos nunca deben mostrarse en UI ni en logs.
5. Las tools deben identificarse internamente con namespace para evitar colisiones.
6. El sistema debe soportar agregar nuevos MCPs internos o externos sin cambios de código en la lógica base de orquestación.

---

## 16. Decisiones recomendadas para la primera iteración

Para reducir complejidad inicial se recomienda:

- Implementar primero soporte para `stdio`.
- Modelar desde el inicio `transport_type` y `connection_config` como genéricos.
- Guardar credenciales cifradas aunque el primer MCP no las use.
- Registrar tools con namespace `server_slug.tool_name`.
- Empezar con el MCP de ventas como caso demostrativo.

En una segunda iteración:

- Añadir soporte a `sse`.
- Añadir healthchecks automáticos.
- Añadir caché persistente de discovery.
- Añadir permisos por rol.

---

## 17. Beneficios de este enfoque

- Permite una arquitectura modular y desacoplada.
- Facilita demostraciones claras del papel del MCP como puente entre LLM y sistemas externos.
- Hace viable incorporar MCPs adicionales en el futuro sin tocar el núcleo del agente.
- Permite soportar tanto integraciones locales como externas con una sola abstracción.
- Alinea la implementación con los requisitos RF-04 y RF-05 y con la Fase 6 definida en el proyecto.

---

## 18. Resumen ejecutivo

Se propone que Django gestione los servidores MCP a través de una entidad `MCPConnection` almacenada en base de datos. Cada registro define el transporte, los parámetros de conexión, las credenciales, el estado operativo y las restricciones de uso de un servidor MCP.

El agente no debe conocer MCPs específicos por código, sino descubrir dinámicamente las tools y resources de todos los MCPs activos autorizados para el contexto actual. Con ello, el sistema podrá integrar el MCP de ventas y futuros MCPs internos o externos mediante configuración, no mediante cambios estructurales en la lógica principal.
