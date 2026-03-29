# Esquema JSON para gráficas en respuestas (F6)

El frontend renderiza gráficas cuando la respuesta del agente incluye un **bloque de código Markdown** con lenguaje `chart` y un JSON válido con el siguiente esquema.

## Formato en la respuesta

El backend (o el LLM) debe incluir en el texto de la respuesta un bloque cercado:

````markdown
```chart
{"chartType": "bar", "title": "Título opcional", "data": { ... }}
```
````

El contenido del bloque debe ser un único objeto JSON (una línea o varias).

## Esquema del JSON

| Campo       | Tipo   | Obligatorio | Descripción                                      |
|------------|--------|-------------|--------------------------------------------------|
| `chartType`| string | Sí          | `"bar"`, `"line"` o `"pie"`                     |
| `title`    | string | No          | Título de la gráfica                             |
| `data`     | object | Sí          | Objeto con `labels` y `datasets`                 |
| `data.labels`   | string[] | Sí       | Etiquetas del eje (o categorías/sectores)       |
| `data.datasets` | array  | Sí          | Lista de series; cada una: `label` y `data` (number[]) |

### Ejemplo — barras

```json
{
  "chartType": "bar",
  "title": "Ventas por región",
  "data": {
    "labels": ["Norte", "Sur", "Este", "Oeste"],
    "datasets": [
      { "label": "2024", "data": [120, 180, 90, 150] },
      { "label": "2023", "data": [100, 160, 80, 130] }
    ]
  }
}
```

### Ejemplo — líneas

```json
{
  "chartType": "line",
  "title": "Evolución mensual",
  "data": {
    "labels": ["Ene", "Feb", "Mar", "Abr"],
    "datasets": [
      { "label": "Ingresos", "data": [10, 12, 11, 14] }
    ]
  }
}
```

### Ejemplo — circular (pie)

```json
{
  "chartType": "pie",
  "title": "Participación por canal",
  "data": {
    "labels": ["Web", "Móvil", "Presencial"],
    "datasets": [
      { "label": "Ventas", "data": [45, 35, 20] }
    ]
  }
}
```

Para `pie` suele usarse un solo elemento en `datasets`; `data` y `labels` deben tener la misma longitud (cada valor corresponde a una porción).

## Integración en el agente

- **Tool de entregables:** una tool que reciba datos (p. ej. de RAG o API) y genere este JSON (o el markdown con el bloque \`\`\`chart) para incluirlo en la respuesta.
- **Prompt:** instruir al modelo para que, cuando el usuario pida una gráfica, devuelva el bloque \`\`\`chart con el JSON anterior en lugar de (o además de) texto.

Si el JSON está mal formado o no cumple el esquema, el frontend muestra el mensaje: «No se pudo mostrar la gráfica (datos inválidos)» o el bloque como código.
