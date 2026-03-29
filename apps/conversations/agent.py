"""
Grafo del agente ReAct (Fase 4).
Usa langgraph.prebuilt.create_react_agent e integra con el catálogo LLM (Fase 2) y tools (RAG, calculadora, system_info).
"""
from typing import List, Optional, Any

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage


def _db_messages_to_langchain(messages: List[Any]) -> List[BaseMessage]:
    """Convierte mensajes de la BD (role, content) a mensajes LangChain."""
    out = []
    for m in messages:
        role = getattr(m, "role", None) or (m.get("role") if isinstance(m, dict) else None)
        content = getattr(m, "content", None) or (m.get("content") if isinstance(m, dict) else "") or ""
        if role == "user":
            out.append(HumanMessage(content=content))
        elif role == "assistant":
            out.append(AIMessage(content=content))
        elif role == "system":
            out.append(SystemMessage(content=content))
    return out


# Instrucción RAG: no incluir sección "Fuentes consultadas" en la respuesta; la UI la muestra aparte.
RAG_SOURCES_INSTRUCTION = """Cuando uses la herramienta search_documents y respondas con base en los fragmentos: NO incluyas en tu respuesta una sección "Fuentes consultadas", "Fuentes" ni listes las fuentes al final. Las fuentes se muestran aparte en la interfaz (botón Fuentes consultadas). Responde solo con el contenido útil; si citas, puedes mencionar brevemente documento o página en el cuerpo del texto."""

# Instrucción para diferenciar preguntas sobre inventario de documentos vs contenido.
RAG_DOCUMENT_CATALOG_INSTRUCTION = """Si el usuario pregunta qué documentos están disponibles, cuáles están indexados, qué fuentes puede consultar o pide una lista de documentos, usa la herramienta list_indexed_documents. Usa search_documents cuando el usuario pregunte por el contenido de esos documentos."""

# Instrucción para preguntas que combinan políticas/documentos con ventas o pedidos.
COMBINED_POLICY_AND_SALES_INSTRUCTION = """Si la pregunta combina políticas/documentos internos con datos de una compra, venta, pedido o devolución, NO respondas con una sola fuente incompleta. Usa analyze_sales_policy_question para reunir contexto de la venta y fragmentos de políticas antes de responder. Si falta un ID de venta/pedido o una fecha necesaria para concluir, pide ese dato explícitamente."""

# Instrucción para que el LLM devuelva gráficas como bloque ```chart con JSON (F6); mismo texto que en llms.views.
CHART_SYSTEM_INSTRUCTION = """Cuando el usuario pida una gráfica, graficar datos o visualizar datos en un gráfico, responde con:
1. Una breve explicación en texto si hace falta.
2. Un bloque de código con lenguaje "chart" que contenga ÚNICAMENTE un JSON válido (sin markdown de imagen ni PNG). El JSON debe tener esta estructura exacta:
   - "chartType": "bar", "line" o "pie"
   - "title": string opcional
   - "data": { "labels": ["etiqueta1", ...], "datasets": [{ "label": "Serie", "data": [número1, ...] }] }

Ejemplo para barras:
```chart
{"chartType": "bar", "title": "Valores por mes", "data": {"labels": ["Enero", "Febrero", "Marzo"], "datasets": [{"label": "Valor", "data": [100, 150, 190]}]}}
```

No generes imágenes PNG ni uses sintaxis de imagen markdown ( ![](...) ). Solo el bloque ```chart con JSON."""


def _build_system_message_for_agent() -> SystemMessage:
    """Mensaje de sistema: global (admin) + APIs REST + MCP (si hay) + instrucción de gráficas (bloque chart JSON)."""
    from apps.conversations.tools import get_active_api_connections, get_active_mcp_tools
    from apps.core.models import get_global_system_prompt

    parts = []
    global_prompt = get_global_system_prompt()
    if global_prompt:
        parts.append(global_prompt)
    apis = get_active_api_connections()
    if apis:
        lines = [
            "APIs REST configuradas (herramienta query_rest_api): usa connection_id y path.",
        ]
        for cid, name, base_url in apis:
            lines.append(f"  - connection_id={cid}: {name} (base: {base_url})")
        lines.append("")
        parts.append("\n".join(lines))
    mcp_tools = get_active_mcp_tools()
    if mcp_tools:
        lines = [
            "Herramientas MCP (usa query_mcp_tool con mcp_tool_name y arguments_json):",
        ]
        for name, desc in mcp_tools:
            lines.append(f"  - {name}: {desc}")
        lines.append("")
        parts.append("\n".join(lines))
    parts.append(RAG_SOURCES_INSTRUCTION)
    parts.append(RAG_DOCUMENT_CATALOG_INSTRUCTION)
    parts.append(COMBINED_POLICY_AND_SALES_INSTRUCTION)
    parts.append(CHART_SYSTEM_INSTRUCTION)
    return SystemMessage(content="\n\n".join(parts))


def get_system_prompt_text() -> str:
    """Devuelve el texto del system prompt usado por el agente (para consulta admin)."""
    return _build_system_message_for_agent().content


def build_agent(connection):
    """
    Construye el agente ReAct con el modelo del catálogo LLM y las herramientas.
    connection: instancia de LLMConnection (Fase 2).
    Incluye tools de RAG, calculadora, system_info y query_rest_api (Fase 5).
    """
    from langgraph.prebuilt import create_react_agent
    from apps.llms.factory import get_chat_model
    from apps.conversations.tools import get_agent_tools

    model = get_chat_model(connection)
    tools = get_agent_tools()
    # LangGraph >=1.0 no acepta state_modifier; el mensaje de sistema se inyecta en run_agent.
    app = create_react_agent(model, tools)
    return app


def run_agent(
    agent,
    user_message: str,
    history: Optional[List[BaseMessage]] = None,
) -> tuple[str, dict]:
    """
    Ejecuta el agente con el mensaje del usuario y el historial opcional.
    Inyecta un mensaje de sistema con las APIs REST disponibles si las hay.
    Las herramientas que usen current_rag_citations/current_tools_used deben estar ya configuradas
    por el llamador (view) antes de invocar.
    Devuelve (texto de la respuesta final, estado final para inspección).
    """
    from langchain_core.messages import HumanMessage

    messages = list(history or [])
    messages.append(HumanMessage(content=user_message))
    # Inyectar system: APIs REST (si hay) + instrucción de gráficas (bloque ```chart con JSON).
    system_msg = _build_system_message_for_agent()
    messages = [system_msg] + messages

    result = agent.invoke({"messages": messages})
    messages_out = result.get("messages", [])
    last_content = ""
    for m in reversed(messages_out):
        if hasattr(m, "content") and m.content and getattr(m, "type", "") == "ai":
            last_content = m.content if isinstance(m.content, str) else str(m.content)
            break
    return last_content or "", result


def extract_tool_calls_from_result(result: dict) -> List[dict]:
    """
    Extrae de los mensajes del agente las invocaciones a herramientas (nombre y argumentos).
    Devuelve una lista de {"name": str, "args": dict} serializable para metadata/API.
    """
    out = []
    messages_out = result.get("messages") or []
    for m in messages_out:
        tool_calls = getattr(m, "tool_calls", None) or []
        for tc in tool_calls:
            if hasattr(tc, "get") and callable(getattr(tc, "get")):
                name = tc.get("name")
                args = tc.get("args") or {}
            else:
                name = getattr(tc, "name", "")
                args = getattr(tc, "args", None) or {}
            if not name:
                continue
            # Asegurar que args es dict serializable
            try:
                args_clean = dict(args) if isinstance(args, dict) else {"_raw": str(args)}
            except (TypeError, ValueError):
                args_clean = {"_raw": str(args)}
            out.append({"name": str(name), "args": args_clean})
    return out
