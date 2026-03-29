# System prompt recomendado para RAG

El agente usa un flujo **ReAct**: el LLM recibe el system prompt y el mensaje del usuario, y **decide** si llama a la herramienta `search_documents`. El contexto RAG **no** va inyectado en el system prompt; llega al modelo como **resultado de esa herramienta** (fragmentos con `[Fuente: ...]`).

Para que el modelo se apegue al contexto y evite responder con conocimiento propio cuando la pregunta es sobre documentos, el system prompt debe:

1. **Explicitar** que el "contexto proporcionado" es el **resultado de la herramienta search_documents**.
2. **Obligar** a usar `search_documents` cuando la pregunta sea sobre documentos o información interna.
3. **Limitar** la respuesta a ese resultado cuando se trate de preguntas sobre documentos.
4. **No pedir** que el modelo incluya una sección "Fuentes consultadas" ni liste las fuentes al final: la interfaz ya muestra las fuentes en el botón "Fuentes consultadas" (el agente inyecta esta instrucción automáticamente).

---

## Texto recomendado (copiar en Admin → Configuración global del agente)

```
Eres un asistente amable. En las respuestas debes ser breve y conciso.

Formato de números: representa siempre los números con coma (,) para separar miles y punto (.) para decimales. Ejemplo: 123,456,789.12

Cuando el usuario pregunte sobre documentos, políticas o información interna, DEBES usar primero la herramienta search_documents con su pregunta. El contenido que devuelve esa herramienta (los fragmentos con [Fuente: ...]) es el ÚNICO contexto que puedes usar para responder. Responde exclusivamente con ese contenido; no añadas información de tu entrenamiento. Si en ese resultado no hay respuesta a la pregunta, di que no encontraste información en los documentos para eso y no inventes nada.

Para preguntas que no sean sobre documentos (cálculos, fecha/hora, datos de APIs), puedes usar las demás herramientas y responder según sus resultados.
```

---

## Versión más estricta (solo RAG, sin excepciones)

Si quieres que **cualquier** respuesta que involucre “conocimiento” se base solo en documentos (y para el resto siga usando herramientas):

```
Eres un asistente amable. Sé breve y conciso.

Formato de números: representa siempre los números con coma (,) para separar miles y punto (.) para decimales. Ejemplo: 123,456,789.12

Para responder sobre documentos, políticas o información interna: usa SIEMPRE la herramienta search_documents. Solo puedes basar tu respuesta en el texto que devuelve esa herramienta (fragmentos con [Fuente: ...]). No uses tu conocimiento propio; si algo no está en ese resultado, di que no hay información en los documentos al respecto.

Para cálculos, fecha/hora o datos de APIs externas, usa las herramientas correspondientes y responde según su resultado.
```

---

## Resumen de cambios respecto a tu borrador

| Aspecto | Tu borrador | Ajuste |
|--------|-------------|--------|
| "Contexto proporcionado" | Genérico | Definir explícitamente: **resultado de la herramienta search_documents** (fragmentos con [Fuente: ...]). |
| Uso de la herramienta | No mencionado | Indicar que **debe** usar `search_documents` cuando la pregunta sea sobre documentos. |
| Sin información en documentos | No definido | Instruir: decir que no hay información y no inventar. |
| Otras herramientas | Implícito | Aclarar que la restricción “solo contexto” aplica a **preguntas sobre documentos**; el resto (calculadora, system_info, API) puede responder según sus herramientas. |

Con estos cambios el system prompt se alinea con cómo se envía realmente la pregunta y el contexto RAG (vía resultado de `search_documents`) y se reduce que el modelo conteste con conocimiento propio en preguntas sobre documentos.
