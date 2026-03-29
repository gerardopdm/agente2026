"""
Herramientas (tools) para el agente ReAct (Fase 4).
- Búsqueda en documentos (RAG de Fase 3).
- Calculadora / evaluación de expresiones.
- Información del sistema (fecha, versión).
- Consulta a APIs REST configuradas (Fase 5).
"""
import ast
import json
import operator
import re
from contextvars import ContextVar
from datetime import datetime
from typing import List, Any, Optional

from django.conf import settings

# Contexto por solicitud: citas RAG y herramientas usadas (para trazabilidad en la respuesta).
current_rag_citations: ContextVar[List[dict]] = ContextVar("current_rag_citations", default=[])
current_tools_used: ContextVar[List[str]] = ContextVar("current_tools_used", default=[])


def _safe_calculator(expression: str) -> str:
    """Evalúa expresiones matemáticas de forma segura (solo números y operadores)."""
    allowed_ops = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
    }

    try:
        tree = ast.parse(expression.strip(), mode="eval")
    except SyntaxError:
        return "Error: expresión no válida."

    def eval_node(node):
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError("Solo números permitidos")
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -eval_node(node.operand)
        if isinstance(node, ast.BinOp):
            left = eval_node(node.left)
            right = eval_node(node.right)
            op = allowed_ops.get(type(node.op))
            if op is None:
                raise ValueError("Operador no permitido")
            return op(left, right)
        raise ValueError("Solo expresiones aritméticas permitidas")

    try:
        result = eval_node(tree.body)
        return str(result)
    except Exception as e:
        return f"Error: {e}"


def search_documents(query: str, k: int = 5) -> str:
    """
    Busca en los documentos indexados (RAG) por la pregunta o términos dados.
    Usa esta herramienta cuando el usuario pregunte sobre contenido de documentos, políticas o información interna.
    """
    tools_used = current_tools_used.get()
    if isinstance(tools_used, list):
        tools_used.append("search_documents")

    try:
        from apps.rag.search import search_rag
    except Exception:
        return "No está disponible la búsqueda en documentos en este momento."

    try:
        fragments, citations = search_rag(query, k=k)
    except Exception as e:
        return f"Error al buscar en documentos: {e}"

    citations_list = current_rag_citations.get()
    if isinstance(citations_list, list):
        for c in citations:
            citations_list.append(c.to_dict())

    if not fragments:
        return "No se encontraron fragmentos relevantes para esa consulta."

    parts = []
    for i, (frag, c) in enumerate(zip(fragments, citations), 1):
        ref = c.format_ref()
        parts.append(f"{ref}\n{frag['content']}")
    return "\n\n---\n\n".join(parts)


def list_indexed_documents(status: str = "indexed") -> str:
    """
    Lista los documentos cargados en la base de conocimiento.
    Usa esta herramienta cuando el usuario pregunte qué documentos están disponibles, cuáles están indexados o qué fuentes puede consultar.
    status: opcional; filtra por estado (pending, indexing, indexed, error). Por defecto muestra solo los disponibles para consulta: indexed.
    """
    tools_used = current_tools_used.get()
    if isinstance(tools_used, list):
        tools_used.append("list_indexed_documents")

    try:
        from apps.rag.models import IndexedDocument
    except Exception:
        return "No está disponible el listado de documentos en este momento."

    status_value = (status or "indexed").strip().lower()
    valid_statuses = {
        IndexedDocument.STATUS_PENDING,
        IndexedDocument.STATUS_INDEXING,
        IndexedDocument.STATUS_INDEXED,
        IndexedDocument.STATUS_ERROR,
    }
    if status_value not in valid_statuses:
        return "Error: status debe ser pending, indexing, indexed o error."

    docs = IndexedDocument.objects.filter(status=status_value).order_by("-uploaded_at")
    if not docs.exists():
        if status_value == IndexedDocument.STATUS_INDEXED:
            return "No hay documentos indexados disponibles para consulta."
        return f"No hay documentos con estado '{status_value}'."

    lines = []
    for doc in docs:
        doc_type = doc.get_doc_type_display()
        chunk_info = f"{doc.chunk_count} fragmentos"
        lines.append(f"- {doc.name} ({doc_type}; {chunk_info})")

    if status_value == IndexedDocument.STATUS_INDEXED:
        header = "Documentos disponibles para consulta:"
    else:
        header = f"Documentos con estado '{status_value}':"
    return header + "\n" + "\n".join(lines)


def _extract_sale_id(text: str) -> Optional[int]:
    """Extrae un ID de venta/pedido/compra desde texto libre si aparece."""
    if not text:
        return None
    patterns = [
        r"\bventa\s*(?:id)?\s*#?\s*(\d+)\b",
        r"\bpedido\s*(?:id)?\s*#?\s*(\d+)\b",
        r"\bcompra\s*(?:id)?\s*#?\s*(\d+)\b",
        r"\borden\s*(?:id)?\s*#?\s*(\d+)\b",
        r"\bfolio\s*#?\s*(\d+)\b",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            try:
                return int(match.group(1))
            except (TypeError, ValueError):
                return None
    return None


def _find_mcp_tool_name_by_suffix(suffix: str) -> Optional[str]:
    """Busca una tool MCP activa cuyo nombre completo termine con el sufijo dado."""
    try:
        from apps.mcps.client import discover_tools, get_active_mcp_connections
    except Exception:
        return None

    for conn in get_active_mcp_connections():
        try:
            for tool in discover_tools(conn):
                name = tool.get("name") or ""
                if name.endswith(suffix):
                    return name
        except Exception:
            continue
    return None


def _get_sale_detail_context(sale_id: int) -> tuple[Optional[dict], str]:
    """Obtiene detalle de venta desde una tool MCP activa, si existe."""
    tool_name = _find_mcp_tool_name_by_suffix(".obtener_detalle_venta")
    if not tool_name:
        return None, "No hay una herramienta MCP activa para obtener el detalle de la venta."

    raw = query_mcp_tool(tool_name, json.dumps({"venta_id": sale_id}, ensure_ascii=False))
    if not raw or raw.startswith("Error"):
        return None, raw or "No fue posible obtener el detalle de la venta."

    try:
        data = json.loads(raw)
        if isinstance(data, dict):
            return data, raw
    except json.JSONDecodeError:
        pass
    return None, raw


def _append_unique_citations(citations: list) -> None:
    """Añade citas al contexto evitando duplicados exactos."""
    citations_list = current_rag_citations.get()
    if not isinstance(citations_list, list):
        return
    seen = {
        (
            c.get("source"),
            c.get("section"),
            c.get("page"),
            c.get("content"),
        )
        for c in citations_list
        if isinstance(c, dict)
    }
    for citation in citations:
        item = citation.to_dict()
        key = (
            item.get("source"),
            item.get("section"),
            item.get("page"),
            item.get("content"),
        )
        if key not in seen:
            citations_list.append(item)
            seen.add(key)


def _search_policy_fragments(question: str, k: int = 4) -> tuple[list[dict], list]:
    """Busca políticas relevantes con fallback temático para devoluciones/reembolsos."""
    from apps.rag.search import search_rag

    queries = [question]
    q_lower = question.lower()
    if any(word in q_lower for word in ("devol", "reembolso", "defecto", "garant", "cambio")):
        queries.append(
            "política de devoluciones plazo devolución cambio de opinión defecto error de envío reembolso fecha de entrega"
        )

    fragments: list[dict] = []
    citations = []
    seen = set()
    for query in queries:
        result_fragments, result_citations = search_rag(query, k=k)
        for frag, citation in zip(result_fragments, result_citations):
            item = citation.to_dict()
            key = (
                item.get("source"),
                item.get("section"),
                item.get("page"),
                item.get("content"),
            )
            if key in seen:
                continue
            fragments.append(frag)
            citations.append(citation)
            seen.add(key)
    return fragments, citations


def analyze_sales_policy_question(
    question: str,
    sale_id: int = 0,
    reference_date: str = "",
) -> str:
    """
    Resuelve preguntas que combinan datos de una compra/venta con políticas o documentos internos.
    Usa esta herramienta cuando el usuario pregunte si una devolución, reembolso o acción es viable según la fecha de la compra y las políticas.
    sale_id: opcional; ID de venta/pedido/compra. Si no se pasa, intenta extraerlo del texto.
    reference_date: opcional; fecha de referencia YYYY-MM-DD. Si no se pasa, usa la fecha actual.
    """
    tools_used = current_tools_used.get()
    if isinstance(tools_used, list):
        tools_used.append("analyze_sales_policy_question")

    resolved_sale_id = sale_id or _extract_sale_id(question)
    effective_reference_date = (reference_date or datetime.now().strftime("%Y-%m-%d")).strip()

    sale_data = None
    sale_context_lines = []
    if resolved_sale_id:
        sale_data, raw_sale_context = _get_sale_detail_context(resolved_sale_id)
        if sale_data:
            sale_date = (sale_data.get("fecha") or "").strip()
            sale_context_lines.append(f"Venta analizada: {resolved_sale_id}")
            sale_context_lines.append(f"Fecha registrada de la venta: {sale_date or 'desconocida'}")
            sale_context_lines.append(f"Cliente: {sale_data.get('cliente', 'N/D')}")
            sale_context_lines.append(f"Ciudad: {sale_data.get('ciudad', 'N/D')}")
            sale_context_lines.append(f"Estado: {sale_data.get('estado', 'N/D')}")
            if sale_data.get("total_venta") is not None:
                sale_context_lines.append(f"Total de la venta: {sale_data.get('total_venta')}")
            if sale_date:
                try:
                    sale_dt = datetime.strptime(sale_date, "%Y-%m-%d").date()
                    ref_dt = datetime.strptime(effective_reference_date, "%Y-%m-%d").date()
                    sale_context_lines.append(
                        f"Días transcurridos entre la fecha de la venta y {effective_reference_date}: {(ref_dt - sale_dt).days}"
                    )
                except ValueError:
                    sale_context_lines.append("No se pudo calcular la diferencia de días por formato de fecha no válido.")
        else:
            sale_context_lines.append(raw_sale_context)
    elif any(word in question.lower() for word in ("venta", "compra", "pedido", "orden", "devol", "reembolso")):
        sale_context_lines.append(
            "No se identificó un ID de venta/pedido en la pregunta. Si hace falta validar una compra concreta, pide al usuario el ID o la fecha exacta."
        )

    try:
        fragments, citations = _search_policy_fragments(question, k=4)
    except Exception as e:
        return f"Error al analizar políticas y ventas: {e}"

    _append_unique_citations(citations)

    if not fragments and not sale_context_lines:
        return "No se encontró contexto suficiente ni en ventas ni en documentos para responder."

    policy_lines = []
    if fragments:
        for frag, citation in zip(fragments, citations):
            policy_lines.append(f"{citation.format_ref()}\n{frag['content']}")
    else:
        policy_lines.append("No se encontraron fragmentos relevantes en las políticas/documentos.")

    analysis_lines = []
    if sale_data and fragments:
        joined_policy_text = "\n".join(frag["content"] for frag in fragments)
        sale_date = (sale_data.get("fecha") or "").strip()
        days_elapsed = None
        if sale_date:
            try:
                sale_dt = datetime.strptime(sale_date, "%Y-%m-%d").date()
                ref_dt = datetime.strptime(effective_reference_date, "%Y-%m-%d").date()
                days_elapsed = (ref_dt - sale_dt).days
            except ValueError:
                days_elapsed = None

        if days_elapsed is not None:
            opinion_match = re.search(r"cambio de opini[oó]n.*?(\d+)\s+d[ií]as", joined_policy_text, flags=re.IGNORECASE | re.DOTALL)
            defect_match = re.search(
                r"(?:defecto|error de env[ií]o).*?(\d+)\s+d[ií]as",
                joined_policy_text,
                flags=re.IGNORECASE | re.DOTALL,
            )
            analysis_lines.append(
                f"Evaluación preliminar con fecha de referencia {effective_reference_date}: han transcurrido {days_elapsed} días desde la venta."
            )
            if opinion_match:
                opinion_days = int(opinion_match.group(1))
                verdict = "sí podría aplicar" if days_elapsed <= opinion_days else "ya no aplicaría por plazo"
                analysis_lines.append(
                    f"Si la devolución es por cambio de opinión, la política encontrada habla de {opinion_days} días: {verdict}."
                )
            if defect_match:
                defect_days = int(defect_match.group(1))
                verdict = "sí podría aplicar" if days_elapsed <= defect_days else "quedaría fuera del plazo estándar"
                analysis_lines.append(
                    f"Si la causa es defecto o error de envío, la política encontrada habla de {defect_days} días: {verdict}."
                )

    sections = []
    if sale_context_lines:
        sections.append("Contexto de la venta:\n" + "\n".join(f"- {line}" for line in sale_context_lines))
    sections.append("Políticas/documentos relevantes:\n" + "\n\n".join(policy_lines))
    if analysis_lines:
        sections.append("Análisis preliminar:\n" + "\n".join(f"- {line}" for line in analysis_lines))
    return "\n\n".join(sections)


def calculator(expression: str) -> str:
    """
    Evalúa una expresión matemática (solo números y operadores: +, -, *, /, //, **).
    Usa esta herramienta cuando el usuario pida calcular algo o hacer operaciones numéricas.
    """
    tools_used = current_tools_used.get()
    if isinstance(tools_used, list):
        tools_used.append("calculator")
    return _safe_calculator(expression)


def system_info() -> str:
    """
    Devuelve información del sistema: fecha y hora actual, versión de la API.
    Usa esta herramienta cuando el usuario pregunte por la fecha, hora o versión.
    """
    tools_used = current_tools_used.get()
    if isinstance(tools_used, list):
        tools_used.append("system_info")
    version = getattr(settings, "API_VERSION", "1.0.0")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return f"Fecha y hora del sistema: {now}. Versión de la API: {version}."


def query_rest_api(
    connection_id: int,
    path: str,
    method: str = "GET",
    params: str = "{}",
) -> str:
    """
    Consulta una API REST configurada en el sistema.
    Usa esta herramienta cuando el usuario pida datos de una API externa (ventas, CRM, catálogos, etc.).
    connection_id: ID de la conexión API activa (entero). path: ruta relativa (ej: users, posts/1).
    method: GET, POST, PUT, PATCH o DELETE. params: JSON con parámetros de consulta o cuerpo (ej: {"userId": 1}).
    """
    tools_used = current_tools_used.get()
    if isinstance(tools_used, list):
        tools_used.append("query_rest_api")
    try:
        from apps.apis.client import call_api
    except Exception:
        return "No está disponible la consulta a APIs en este momento."
    try:
        params_dict = json.loads(params) if isinstance(params, str) else (params or {})
    except json.JSONDecodeError:
        return "Error: 'params' debe ser un JSON válido (ej: {} o {\"key\": \"value\"})."
    result = call_api(connection_id=connection_id, path=path, method=method or "GET", params=params_dict)
    if result.get("success"):
        data = result.get("data")
        if data is None:
            return "Petición completada sin contenido en la respuesta."
        return json.dumps(data, ensure_ascii=False, indent=2)
    return f"Error en la API: {result.get('error', 'Error desconocido')}"


def get_active_api_connections():
    """Devuelve lista de conexiones API activas para documentar en el agente."""
    from apps.apis.models import APIConnection
    return list(APIConnection.objects.filter(is_active=True).values_list("id", "name", "base_url"))


def query_mcp_tool(mcp_tool_name: str, arguments_json: str = "{}") -> str:
    """
    Invoca una herramienta de un servidor MCP configurado.
    mcp_tool_name: nombre completo de la tool (ej: ventas.listar_ventas, ventas.obtener_detalle_venta).
    arguments_json: argumentos en JSON (ej: {} o {"venta_id": 1}).
    Usa esta herramienta cuando el usuario pida información de ventas u otros datos expuestos por MCPs.
    """
    tools_used = current_tools_used.get()
    if isinstance(tools_used, list):
        tools_used.append("query_mcp_tool")
    try:
        from apps.mcps.client import call_tool, get_active_mcp_connections
    except Exception:
        return "No está disponible la conexión a servidores MCP en este momento."
    try:
        args = json.loads(arguments_json) if isinstance(arguments_json, str) else (arguments_json or {})
    except json.JSONDecodeError:
        return "Error: arguments_json debe ser un JSON válido (ej: {} o {\"venta_id\": 1})."
    connections = get_active_mcp_connections()
    # Resolver conexión por prefijo (parte antes del punto en mcp_tool_name)
    if "." in mcp_tool_name:
        prefix = mcp_tool_name.split(".", 1)[0]
        connection = None
        for c in connections:
            if c.get_tool_prefix() == prefix:
                connection = c
                break
        if not connection:
            return f"No se encontró ningún servidor MCP activo con prefijo '{prefix}'. Herramientas disponibles: " + ", ".join(
                f"{c.get_tool_prefix()}.*" for c in connections
            )
    else:
        return "mcp_tool_name debe tener formato 'prefijo.nombre_tool' (ej: ventas.listar_ventas)."
    return call_tool(connection, mcp_tool_name, args)


def get_active_mcp_tools():
    """Devuelve lista de tools MCP disponibles (nombre completo, descripción) para el prompt del agente."""
    try:
        from apps.mcps.client import discover_tools, get_active_mcp_connections
    except Exception:
        return []
    out = []
    for conn in get_active_mcp_connections():
        try:
            for t in discover_tools(conn):
                out.append((t["name"], t.get("description") or t.get("original_name", "")))
        except Exception:
            continue
    return out


def get_agent_tools():
    """Lista de herramientas (callables) para el agente. LangGraph prebuilt acepta funciones con docstring."""
    tools = [
        search_documents,
        list_indexed_documents,
        analyze_sales_policy_question,
        calculator,
        system_info,
        query_rest_api,
    ]
    try:
        from apps.mcps.client import get_active_mcp_connections
        if get_active_mcp_connections():
            tools.append(query_mcp_tool)
    except Exception:
        pass
    return tools
