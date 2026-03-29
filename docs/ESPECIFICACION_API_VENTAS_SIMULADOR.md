# Especificación: API de Ventas Simuladas

## 1. Objetivo y alcance

Esta especificación define una **API de simulación de ventas** que expone datos de ventas ficticios almacenados en una base de datos SQLite3. El propósito es:

- Simular el acceso a una fuente de datos estructurada (por ejemplo, un ERP o sistema de ventas) sin depender de sistemas externos reales.
- Servir como base para que el agente conversacional (y, en una fase posterior, un servidor MCP) consulte información de ventas de forma programática.
- Proporcionar dos niveles de consulta: **resumen global** de ventas y **detalle por venta** (cabecera + partidas).

La API se implementará en una **carpeta dedicada dentro del proyecto** (por ejemplo `api_ventas/` o `sales_simulator_api/`), de forma que pueda ejecutarse de manera independiente o integrarse al ecosistema existente.

---

## 2. Modelo de datos

### 2.1 Base de datos

- **Motor:** SQLite3.
- **Ubicación del archivo:** Dentro del proyecto (por ejemplo `api_ventas/data/ventas.db` o similar), con posibilidad de configurarla por variable de entorno.
- **Creación e inicialización:** La API debe poder crear la base de datos y las tablas si no existen, y poblar datos de ejemplo (ventas y partidas simuladas) mediante un script o comando de inicialización.

### 2.2 Tabla: Ventas (cabecera)

Cada fila representa **una venta** (documento o factura).

| Columna   | Tipo        | Descripción                          |
|----------|-------------|--------------------------------------|
| `id`     | INTEGER     | Clave primaria, autogenerada.        |
| `cliente`| TEXT        | Nombre del cliente.                  |
| `fecha`  | TEXT/DATE   | Fecha de la venta (ISO 8601 o DATE). |
| `ciudad` | TEXT        | Ciudad donde se realizó la venta.    |
| `estado` | TEXT        | Estado o región.                     |

- Se recomienda índice en `fecha` y, si se filtran por ubicación, en `ciudad` y `estado`.

### 2.3 Tabla: Partidas (líneas de venta)

Cada fila representa **una línea o partida** de una venta (producto, cantidad e importe).

| Columna    | Tipo    | Descripción                                    |
|-----------|---------|------------------------------------------------|
| `id`      | INTEGER | Clave primaria, autogenerada.                  |
| `venta_id`| INTEGER | Clave foránea a la tabla Ventas.               |
| `producto`| TEXT    | Nombre o descripción del producto.             |
| `cantidad`| REAL    | Cantidad vendida (permite decimales si aplica).|
| `importe` | REAL    | Importe de la línea (precio × cantidad o total).|

- Relación: varias partidas pertenecen a una venta (`venta_id` → `Ventas.id`).
- Índice en `venta_id` para consultas por venta.

### 2.4 Relación

```
Ventas (1) ───────────< (N) Partidas
    id  <────────────────── venta_id
```

---

## 3. Endpoints

### 3.1 Resumen global de ventas

- **Propósito:** Obtener información agregada o listada de las ventas (por ejemplo totales, conteos, listado de ventas con resumen).
- **Método y ruta sugeridos:** `GET /ventas/` o `GET /api/ventas/`.
- **Comportamiento:**
  - Devolver un listado de ventas con datos de cabecera (id, cliente, fecha, ciudad, estado).
  - Opcionalmente incluir totales por venta (suma de `importe` de sus partidas) o parámetros de filtro (por rango de fechas, ciudad, estado).
- **Respuesta:** JSON (lista de objetos de venta; cada uno puede incluir un campo calculado como `total` si se desea).

**Ejemplo de respuesta (estructura sugerida):**

```json
{
  "ventas": [
    {
      "id": 1,
      "cliente": "Acme Corp",
      "fecha": "2025-01-15",
      "ciudad": "Ciudad de México",
      "estado": "CDMX",
      "total": 15200.50
    }
  ],
  "total_registros": 1
}
```

- **Códigos de respuesta:** `200` (éxito), `500` (error interno).

### 3.2 Detalle de una venta

- **Propósito:** Obtener una venta concreta con todas sus partidas (producto, cantidad, importe).
- **Método y ruta sugeridos:** `GET /ventas/{id}/` o `GET /api/ventas/{id}/`.
- **Parámetros de ruta:** `id` (identificador de la venta).
- **Comportamiento:**
  - Devolver la cabecera de la venta (id, cliente, fecha, ciudad, estado).
  - Incluir la lista de partidas asociadas (producto, cantidad, importe).
  - Opcionalmente un campo `total_venta` (suma de importes de partidas).
- **Respuesta:** JSON (objeto venta + array de partidas).

**Ejemplo de respuesta (estructura sugerida):**

```json
{
  "id": 1,
  "cliente": "Acme Corp",
  "fecha": "2025-01-15",
  "ciudad": "Ciudad de México",
  "estado": "CDMX",
  "partidas": [
    {
      "id": 1,
      "producto": "Producto A",
      "cantidad": 10,
      "importe": 5000.00
    },
    {
      "id": 2,
      "producto": "Producto B",
      "cantidad": 5,
      "importe": 10200.50
    }
  ],
  "total_venta": 15200.50
}
```

- **Códigos de respuesta:** `200` (éxito), `404` (venta no encontrada), `500` (error interno).

---

## 4. Requisitos no funcionales (recomendaciones)

- **Tecnología:** Implementación en Python (FastAPI o Flask recomendados para una API ligera en carpeta propia; alternativa: app Django dentro del mismo proyecto).
- **Documentación:** Es deseable exponer documentación OpenAPI/Swagger (por ejemplo `/docs` en FastAPI) para facilitar pruebas y futura integración con MCP.
- **Datos de prueba:** Incluir un mecanismo (script o comando) para crear la base SQLite y cargar ventas y partidas de ejemplo de forma reproducible.
- **Configuración:** Ruta de la base de datos y, si aplica, puerto/host de la API configurables por variables de entorno o archivo de configuración.

---

## 5. Fases posteriores (roadmap)

- **Fase actual:** Solo la API REST con los dos endpoints descritos.
- **Fase siguiente:** Un **servidor MCP** que se conecte a esta API (o a la base de datos) para exponer las mismas capacidades de consulta al agente mediante el protocolo MCP. La API queda como contrato estable para que el MCP consuma los datos de ventas de forma homogénea.

---

## 6. Resumen de entregables

| Entregable                         | Descripción                                                                 |
|------------------------------------|-----------------------------------------------------------------------------|
| Base de datos SQLite               | Archivo `.db` con tablas `ventas` y `partidas` y datos simulados.          |
| Endpoint resumen global            | `GET /ventas/` (o equivalente) con listado de ventas y totales.             |
| Endpoint detalle por venta         | `GET /ventas/{id}/` (o equivalente) con cabecera y partidas.               |
| Documentación de la API            | OpenAPI/Swagger y este documento de especificación.                        |
| Script/comando de inicialización   | Creación de BD y carga de datos de ejemplo.                                |

---

## 7. Glosario

- **Venta:** Documento o transacción de venta (cabecera) con atributos cliente, fecha, ciudad, estado.
- **Partida:** Línea de detalle de una venta: producto, cantidad e importe.
- **API de simulación:** API que no se conecta a un sistema real de ventas sino a una base de datos local con datos ficticios, para desarrollo y pruebas.
