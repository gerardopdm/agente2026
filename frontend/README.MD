# Frontend — Agente LLM 2026

Interfaz de usuario del agente conversacional (React + Vite + TypeScript + Tailwind).

## Requisitos

- **Node.js** 18+ (recomendado 20+)
- **npm** 9+

## Instalación

```bash
cd frontend
npm install
```

## Ejecución en desarrollo

```bash
npm run dev
```

La aplicación se abre en **http://localhost:5173**.

El proxy de Vite redirige `/auth` y `/api` al backend en **http://127.0.0.1:8000**. Para que login y chat funcionen, el servidor Django debe estar en marcha:

```bash
# En otra terminal, desde la raíz del proyecto (con el entorno agente2026 activo)
python manage.py runserver
```

## Build para producción

```bash
npm run build
```

Los artefactos quedan en `dist/`.

## Vista previa del build

```bash
npm run preview
```

Sirve el contenido de `dist/` en un servidor local (útil para probar el build antes de desplegar).

## Estructura breve

- `src/pages/` — Pantallas (Login, Chat, Documentos).
- `src/components/` — Componentes reutilizables (Layout, MarkdownContent, SourcesBlock, etc.).
- `src/api/` — Clientes de la API (auth, chat, documents).
- `src/auth/` — Contexto de autenticación y rutas protegidas.

## Gráficas en el chat (F6)

Las respuestas del agente pueden incluir gráficas si el texto contiene un bloque de código con lenguaje `chart` y un JSON válido. Esquema y ejemplos: [../docs/CHART_JSON_SCHEMA.MD](../docs/CHART_JSON_SCHEMA.MD).
