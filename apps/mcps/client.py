"""
Cliente MCP para conectar a servidores MCP registrados (Fase 6).
Soporta transporte stdio; SSE preparado para evolución futura.
"""
from __future__ import annotations

import asyncio
import json
import logging
from typing import Any, Optional

from .models import MCPConnection

logger = logging.getLogger(__name__)


def _run_async(coro):
    """Ejecuta una corutina desde contexto síncrono (Django)."""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # Si ya hay un loop (ej. async view), crear uno nuevo en thread
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                future = pool.submit(asyncio.run, coro)
                return future.result()
    except RuntimeError:
        pass
    return asyncio.run(coro)


def _build_stdio_params(connection: MCPConnection) -> dict[str, Any]:
    """Construye parámetros para StdioServerParameters desde connection_config."""
    cfg = connection.connection_config or {}
    command = cfg.get("command") or "python"
    args = cfg.get("args") or []
    env = cfg.get("env") or {}
    cwd = cfg.get("cwd")
    # Fusionar con entorno actual para que el proceso tenga PATH, etc.
    import os
    full_env = dict(os.environ)
    full_env.update(env)
    return {
        "command": command,
        "args": list(args),
        "env": full_env,
        "cwd": cwd,
    }


async def _discover_tools_async(connection: MCPConnection) -> list[dict[str, Any]]:
    """Descubre las tools de un servidor MCP (async). Solo transporte stdio."""
    from mcp import ClientSession
    from mcp.client.stdio import StdioServerParameters, stdio_client

    if connection.transport_type != "stdio":
        logger.warning("MCP cliente solo implementa stdio por ahora; %s ignorado.", connection.slug)
        return []

    params = _build_stdio_params(connection)
    server_params = StdioServerParameters(
        command=params["command"],
        args=params["args"],
        env=params["env"],
    )

    tools_out = []
    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                result = await session.list_tools()
                prefix = connection.get_tool_prefix()
                for t in getattr(result, "tools", []) or []:
                    name = getattr(t, "name", None) or (t.get("name") if isinstance(t, dict) else None)
                    if not name:
                        continue
                    display = getattr(t, "description", None) or (t.get("description") if isinstance(t, dict) else "")
                    input_schema = getattr(t, "inputSchema", None) or (t.get("inputSchema") if isinstance(t, dict) else {})
                    internal_name = f"{prefix}.{name}" if prefix else name
                    tools_out.append({
                        "name": internal_name,
                        "original_name": name,
                        "description": display or "",
                        "input_schema": input_schema,
                        "server_slug": connection.slug,
                    })
    except Exception as e:
        logger.exception("Error descubriendo tools MCP %s: %s", connection.slug, e)
    return tools_out


def discover_tools(connection: MCPConnection) -> list[dict[str, Any]]:
    """Descubre las tools expuestas por un servidor MCP (síncrono)."""
    return _run_async(_discover_tools_async(connection))


async def _call_tool_async(
    connection: MCPConnection,
    tool_name: str,
    arguments: dict[str, Any],
) -> str:
    """Invoca una tool en el servidor MCP (async). tool_name puede ser 'prefix.name' o 'name'."""
    from mcp import ClientSession, types
    from mcp.client.stdio import StdioServerParameters, stdio_client

    if connection.transport_type != "stdio":
        return f"Error: transporte {connection.transport_type} no soportado aún."

    prefix = connection.get_tool_prefix()
    if tool_name.startswith(prefix + "."):
        original_name = tool_name[len(prefix) + 1:]
    else:
        original_name = tool_name

    params = _build_stdio_params(connection)
    server_params = StdioServerParameters(
        command=params["command"],
        args=params["args"],
        env=params["env"],
    )

    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                result = await session.call_tool(original_name, arguments or {})
                content_list = getattr(result, "content", []) or []
                texts = []
                for block in content_list:
                    if isinstance(block, types.TextContent):
                        texts.append(block.text)
                    elif hasattr(block, "text"):
                        texts.append(block.text)
                    elif isinstance(block, dict) and block.get("type") == "text":
                        texts.append(block.get("text", ""))
                if result.isError if hasattr(result, "isError") else getattr(result, "is_error", False):
                    return "Error MCP: " + ("; ".join(texts) or "Error desconocido")
                return "\n".join(texts) if texts else "Sin salida."
    except Exception as e:
        logger.exception("Error llamando tool MCP %s.%s: %s", connection.slug, original_name, e)
        return f"Error al invocar herramienta MCP: {e}"


def call_tool(
    connection: MCPConnection,
    tool_name: str,
    arguments: Optional[dict[str, Any]] = None,
) -> str:
    """Invoca una tool en el servidor MCP (síncrono)."""
    return _run_async(_call_tool_async(connection, tool_name, arguments or {}))


def get_active_mcp_connections():
    """Devuelve las conexiones MCP activas ordenadas por prioridad."""
    return list(MCPConnection.objects.filter(is_active=True).order_by("-priority", "name"))
