# Fase 5 — APIs y fuentes estructuradas: pruebas

## Resumen

- **Modelo:** `APIConnection` en `apps.apis` (nombre, base_url, auth_method, credenciales cifradas, default_params, timeout, is_active).
- **Panel:** Django Admin en `/admin/` → Conexiones API (CRUD, credenciales write-only).
- **API REST:** `GET/POST/PUT/PATCH/DELETE /api/apis/connections/` y `POST /api/apis/connections/{id}/test/` para probar.
- **Herramienta del agente:** `query_rest_api(connection_id, path, method, params)`; las conexiones activas se inyectan en el system prompt.

## Probar con JSONPlaceholder

[JSONPlaceholder](https://jsonplaceholder.typicode.com/) es una API REST de prueba pública (sin auth).

### 1. Crear la conexión

**Desde Django Admin:**

1. Ir a `/admin/apis/apiconnection/add/`.
2. Nombre: `JSONPlaceholder`.
3. URL base: `https://jsonplaceholder.typicode.com`.
4. Método de autenticación: **Sin autenticación**.
5. Dejar credenciales en blanco. Activar. Guardar.

**Desde la API (con token JWT):**

```bash
curl -X POST "http://localhost:8000/api/apis/connections/" \
  -H "Authorization: Bearer <TU_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"name":"JSONPlaceholder","base_url":"https://jsonplaceholder.typicode.com","auth_method":"none","is_active":true}'
```

### 2. Probar la conexión (endpoint de test)

```bash
# Obtener el id de la conexión (ej: 1)
curl -X POST "http://localhost:8000/api/apis/connections/1/test/" \
  -H "Authorization: Bearer <TU_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"path":"posts/1","method":"GET"}'
```

Respuesta esperada: `{"success": true, "data": {...}, "status_code": 200}`.

### 3. Probar desde el agente (conversación)

1. Crear una conversación: `POST /api/conversations/` con `{"title": "Prueba API"}`.
2. Enviar mensaje: `POST /api/conversations/{id}/messages/` con `{"content": "¿Qué devuelve la API de JSONPlaceholder para el post con id 1?"}`.

El agente debería invocar la herramienta `query_rest_api` con `connection_id=1`, `path=posts/1`, `method=GET` y responder con los datos del post.

## Criterio de aceptación (plan)

- Registrar una API (ej. JSONPlaceholder o API interna) y activarla.
- Pregunta en lenguaje natural que requiera esos datos; ver que el agente invoca la tool y responde con datos de la API.
