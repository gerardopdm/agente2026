"""
Endpoint de prueba de LLM: POST /api/chat/test-llm (Fase 2).
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter
from langchain_core.messages import SystemMessage, HumanMessage

from apps.core.models import get_global_system_prompt
from .models import LLMConnection
from .factory import get_chat_model

# Instrucción para que el LLM devuelva gráficas como JSON en bloque ```chart (F6).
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


@extend_schema(
    tags=["Chat"],
    parameters=[
        OpenApiParameter(name="connection_id", type=int, required=False, description="ID de conexión; si no se envía, se usa la conexión por defecto."),
    ],
    request={
        "application/json": {
            "type": "object",
            "required": ["message"],
            "properties": {
                "message": {"type": "string", "description": "Mensaje a enviar al modelo."},
                "connection_id": {"type": "integer", "description": "Opcional. ID de la conexión LLM."},
            },
        }
    },
    responses={200: {"description": "Respuesta del modelo."}},
)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def test_llm(request: Request):
    """
    Envía un mensaje al modelo configurado. Sin memoria ni herramientas.
    """
    message = (request.data.get("message") or "").strip()
    if not message:
        return Response(
            {"error": "El campo 'message' es obligatorio y no puede estar vacío."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    connection_id = request.data.get("connection_id")
    # Si no se envía, es 0 o vacío → usar conexión por defecto
    if connection_id and connection_id > 0:
        try:
            connection = LLMConnection.objects.get(pk=connection_id, is_active=True)
        except LLMConnection.DoesNotExist:
            return Response(
                {"error": f"No existe una conexión activa con id {connection_id}."},
                status=status.HTTP_404_NOT_FOUND,
            )
    else:
        connection = LLMConnection.objects.filter(is_active=True, is_default=True).first()
        if not connection:
            return Response(
                {"error": "No hay ninguna conexión LLM marcada como por defecto. Crea una en el admin y márcala como 'por defecto'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

    try:
        chat = get_chat_model(connection)
        system_content = get_global_system_prompt()
        if system_content:
            system_content = system_content + "\n\n" + CHART_SYSTEM_INSTRUCTION
        else:
            system_content = CHART_SYSTEM_INSTRUCTION
        messages = [SystemMessage(content=system_content), HumanMessage(content=message)]
        response = chat.invoke(messages)
        text = response.content if hasattr(response, "content") else str(response)
        return Response({"response": text, "connection_id": connection.pk, "model": connection.default_model})
    except Exception as e:
        return Response(
            {"error": f"Error al llamar al modelo: {str(e)}"},
            status=status.HTTP_502_BAD_GATEWAY,
        )
