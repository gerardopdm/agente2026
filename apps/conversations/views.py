"""
API de conversación (Fase 4).
- POST /api/conversations: crear conversación.
- GET /api/conversations: listar conversaciones del usuario.
- GET /api/conversations/{id}: detalle con mensajes.
- POST /api/conversations/{id}/messages: enviar mensaje; ejecuta agente y devuelve respuesta con citas.
- GET /api/conversations/{id}/status: feedback de estado (polling) — último estado conocido.
"""
import json
from django.http import StreamingHttpResponse
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter

from apps.llms.models import LLMConnection
from apps.llms.factory import get_chat_model
from .models import Conversation, Message
from .serializers import (
    ConversationSerializer,
    ConversationListSerializer,
    MessageSerializer,
    CreateConversationSerializer,
    SendMessageSerializer,
    UpdateConversationSerializer,
)
from .tools import current_rag_citations, current_tools_used
from .agent import (
    build_agent,
    run_agent,
    _db_messages_to_langchain,
    get_system_prompt_text,
    extract_tool_calls_from_result,
)


# Estado por conversación para polling (RNF-03). En producción usar cache/redis.
import threading
_conversation_status_lock = threading.Lock()
_conversation_status_store: dict = {}


def _get_connection(connection_id=None):
    if connection_id:
        return LLMConnection.objects.get(pk=connection_id, is_active=True)
    return LLMConnection.objects.filter(is_active=True, is_default=True).first()


def _assistant_message_metadata(connection, sources, tools_used, tool_calls):
    """Metadata del mensaje del asistente: citas, herramientas y modelo LLM usado."""
    return {
        "sources": sources,
        "tools_used": tools_used,
        "tool_calls": tool_calls,
        "llm_model": connection.default_model,
        "llm_provider_label": connection.get_provider_display(),
    }


@extend_schema(
    tags=["Conversaciones"],
    request=CreateConversationSerializer,
    responses={200: ConversationListSerializer(many=True), 201: ConversationSerializer},
)
@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def conversation_list_or_create(request: Request):
    """GET: lista las conversaciones del usuario. POST: crea una nueva conversación."""
    if request.method == "POST":
        ser = CreateConversationSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        title = (ser.validated_data.get("title") or "Nueva conversación").strip() or "Nueva conversación"
        conv = Conversation.objects.create(user=request.user, title=title[:255])
        return Response(ConversationSerializer(conv).data, status=status.HTTP_201_CREATED)
    convs = Conversation.objects.filter(user=request.user, deleted_at__isnull=True)
    return Response(ConversationListSerializer(convs, many=True).data)


def _get_active_conversation(request, pk):
    """Obtiene una conversación activa (no borrada) del usuario o None."""
    return Conversation.objects.filter(
        pk=pk, user=request.user, deleted_at__isnull=True
    ).first()


@extend_schema(
    tags=["Conversaciones"],
    parameters=[OpenApiParameter("id", int, OpenApiParameter.PATH)],
    request=UpdateConversationSerializer,
    responses={
        200: ConversationSerializer,
        204: {"description": "Conversación marcada como eliminada (borrado lógico)."},
        404: None,
    },
)
@api_view(["GET", "PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
def conversation_detail(request: Request, pk: int):
    """GET: detalle con mensajes. PATCH: actualizar título. DELETE: borrado lógico."""
    conv = _get_active_conversation(request, pk)
    if not conv:
        return Response({"error": "Conversación no encontrada."}, status=status.HTTP_404_NOT_FOUND)

    if request.method == "DELETE":
        from django.utils import timezone
        conv.deleted_at = timezone.now()
        conv.save(update_fields=["deleted_at", "updated_at"])
        return Response(status=status.HTTP_204_NO_CONTENT)

    if request.method == "PATCH":
        ser = UpdateConversationSerializer(data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        conv.title = (ser.validated_data.get("title") or "").strip()[:255] or "Sin título"
        conv.save(update_fields=["title", "updated_at"])
        data = ConversationSerializer(conv).data
        data["messages"] = MessageSerializer(conv.messages.all(), many=True).data
        return Response(data)

    data = ConversationSerializer(conv).data
    data["messages"] = MessageSerializer(conv.messages.all(), many=True).data
    return Response(data)


@extend_schema(
    tags=["Conversaciones"],
    parameters=[OpenApiParameter("id", int, OpenApiParameter.PATH)],
    responses={200: {"description": "Último estado: idle, thinking, searching_documents, calculating, etc."}},
)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def conversation_status(request: Request, pk: int):
    """Feedback de estado (RNF-03): polling del estado actual del agente para esta conversación."""
    if not _get_active_conversation(request, pk):
        return Response({"error": "Conversación no encontrada."}, status=status.HTTP_404_NOT_FOUND)
    with _conversation_status_lock:
        last = _conversation_status_store.get(pk, "idle")
    return Response({"conversation_id": pk, "status": last})


@extend_schema(
    tags=["Conversaciones"],
    responses={
        200: {"type": "object", "properties": {"system_prompt": {"type": "string"}}},
        403: {"description": "Solo el usuario admin puede consultar el system prompt."},
    },
)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def conversation_system_prompt(request: Request):
    """Devuelve el system prompt usado en las conversaciones. Solo usuario admin."""
    if getattr(request.user, "username", None) != "admin":
        return Response(
            {"error": "Solo el usuario admin puede consultar el system prompt."},
            status=status.HTTP_403_FORBIDDEN,
        )
    return Response({"system_prompt": get_system_prompt_text()})


def _run_agent_sync(conv_id: int, user_message: str, connection, citations_list: list, tools_list: list):
    """
    Ejecuta el agente; las herramientas rellenan citations_list y tools_list vía context vars.
    El llamador debe haber hecho current_rag_citations.set(citations_list) y current_tools_used.set(tools_list).
    Devuelve (response_text, result) para que el llamador pueda extraer tool_calls.
    """
    current_rag_citations.set(citations_list)
    current_tools_used.set(tools_list)

    conv = Conversation.objects.get(pk=conv_id)
    history_msgs = list(conv.messages.filter(role__in=["user", "assistant"]).order_by("created_at"))
    history = _db_messages_to_langchain(history_msgs)

    agent = build_agent(connection)
    response_text, result = run_agent(agent, user_message, history=history)
    return response_text, result


@extend_schema(
    tags=["Conversaciones"],
    parameters=[OpenApiParameter("id", int, OpenApiParameter.PATH)],
    request=SendMessageSerializer,
    responses={
        200: {
            "description": "Respuesta del agente con citas y herramientas usadas.",
            "type": "object",
            "properties": {
                "message": {"type": "object", "description": "Mensaje del asistente guardado."},
                "content": {"type": "string", "description": "Texto de la respuesta."},
                "sources": {"type": "array", "description": "Citas RAG cuando se usó búsqueda en documentos."},
                "tools_used": {"type": "array", "items": {"type": "string"}, "description": "Herramientas invocadas."},
                "tool_calls": {
                    "type": "array",
                    "description": "Invocaciones con nombre y argumentos (para admin).",
                    "items": {"type": "object", "properties": {"name": {"type": "string"}, "args": {"type": "object"}}},
                },
                "llm_model": {"type": "string", "description": "Nombre del modelo de lenguaje usado."},
                "llm_provider_label": {"type": "string", "description": "Proveedor del modelo (etiqueta legible)."},
            },
        },
    },
)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def conversation_send_message(request: Request, pk: int):
    """
    Envía un mensaje a la conversación; ejecuta el agente ReAct y devuelve la respuesta.
    Incluye citas (sources) cuando se usa RAG y lista de herramientas usadas (trazabilidad).
    """
    conv = _get_active_conversation(request, pk)
    if not conv:
        return Response({"error": "Conversación no encontrada."}, status=status.HTTP_404_NOT_FOUND)

    ser = SendMessageSerializer(data=request.data)
    ser.is_valid(raise_exception=True)
    content = ser.validated_data["content"].strip()
    connection_id = ser.validated_data.get("connection_id")
    stream = ser.validated_data.get("stream", False)

    if not content:
        return Response(
            {"error": "El contenido del mensaje no puede estar vacío."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        connection = _get_connection(connection_id)
    except LLMConnection.DoesNotExist:
        return Response(
            {"error": f"No existe una conexión LLM activa con id {connection_id}."},
            status=status.HTTP_404_NOT_FOUND,
        )
    if not connection:
        return Response(
            {"error": "No hay ninguna conexión LLM por defecto. Configura una en el admin."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Guardar mensaje de usuario
    user_msg = Message.objects.create(conversation=conv, role=Message.ROLE_USER, content=content)

    if stream:
        return _stream_agent_response(request, conv, connection, content, user_msg)

    with _conversation_status_lock:
        _conversation_status_store[pk] = "thinking"

    citations_list = []
    tools_list = []
    try:
        response_text, result = _run_agent_sync(conv.pk, content, connection, citations_list, tools_list)
        sources = list(citations_list)
        tools_used = list(tools_list)
        tool_calls = extract_tool_calls_from_result(result)
    except Exception as e:
        with _conversation_status_lock:
            _conversation_status_store[pk] = "error"
        return Response(
            {"error": f"Error al ejecutar el agente: {str(e)}"},
            status=status.HTTP_502_BAD_GATEWAY,
        )
    finally:
        with _conversation_status_lock:
            _conversation_status_store[pk] = "idle"

    # Guardar respuesta del asistente (tool_calls solo para trazabilidad admin)
    meta = _assistant_message_metadata(connection, sources, tools_used, tool_calls)
    assistant_msg = Message.objects.create(
        conversation=conv,
        role=Message.ROLE_ASSISTANT,
        content=response_text,
        metadata=meta,
    )
    conv.save()  # updated_at

    return Response({
        "message": MessageSerializer(assistant_msg).data,
        "content": response_text,
        "sources": sources,
        "tools_used": tools_used,
        "tool_calls": tool_calls,
        "llm_model": meta["llm_model"],
        "llm_provider_label": meta["llm_provider_label"],
    })


def _stream_agent_response(request: Request, conv: Conversation, connection, user_content: str, user_msg: Message):
    """Responde con SSE: eventos de estado y mensaje final (RNF-03)."""
    def event_stream():
        citations_list = []
        tools_list = []
        try:
            yield f"event: status\ndata: {json.dumps({'status': 'thinking'})}\n\n"
            response_text, result = _run_agent_sync(conv.pk, user_content, connection, citations_list, tools_list)
            sources = list(citations_list)
            tools_used = list(tools_list)
            tool_calls = extract_tool_calls_from_result(result)
            meta = _assistant_message_metadata(connection, sources, tools_used, tool_calls)
            assistant_msg = Message.objects.create(
                conversation=conv,
                role=Message.ROLE_ASSISTANT,
                content=response_text,
                metadata=meta,
            )
            conv.save()
            yield f"event: message\ndata: {json.dumps({'message': MessageSerializer(assistant_msg).data, 'content': response_text, 'sources': sources, 'tools_used': tools_used, 'tool_calls': tool_calls, 'llm_model': meta['llm_model'], 'llm_provider_label': meta['llm_provider_label']})}\n\n"
        except Exception as e:
            yield f"event: error\ndata: {json.dumps({'error': str(e)})}\n\n"

    return StreamingHttpResponse(
        event_stream(),
        content_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
