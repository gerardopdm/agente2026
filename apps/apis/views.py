"""
API REST para CRUD de conexiones API (Fase 5).
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter

from .models import APIConnection
from .serializers import APIConnectionSerializer, APIConnectionCreateUpdateSerializer
from .client import call_api


@extend_schema(tags=["Conexiones API"])
class APIConnectionViewSet(viewsets.ModelViewSet):
    """
    CRUD de conexiones a APIs REST.
    List/Retrieve no exponen credenciales. Create/Update aceptan campo 'credentials' (write-only).
    """
    permission_classes = [IsAuthenticated]
    queryset = APIConnection.objects.all()

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return APIConnectionCreateUpdateSerializer
        return APIConnectionSerializer

    @extend_schema(
        description="Prueba la conexión haciendo una petición GET al path indicado.",
        parameters=[
            OpenApiParameter("path", str, description="Ruta relativa (ej: users, posts/1)"),
            OpenApiParameter("method", str, description="GET, POST, etc.", default="GET"),
        ],
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "method": {"type": "string", "default": "GET"},
                    "params": {"type": "object"},
                },
            }
        },
        responses={200: {"description": "Resultado de la petición (success + data o error)"}},
    )
    @action(detail=True, methods=["post"], url_path="test")
    def test_connection(self, request, pk=None):
        """Ejecuta una petición de prueba a la API configurada."""
        conn = self.get_object()
        path = (request.data.get("path") or request.query_params.get("path") or "").strip() or "."
        method = (request.data.get("method") or request.query_params.get("method") or "GET").upper()
        params = request.data.get("params") or request.query_params.get("params")
        if isinstance(params, str):
            import json
            try:
                params = json.loads(params)
            except json.JSONDecodeError:
                params = {}
        result = call_api(connection_id=conn.pk, path=path, method=method, params=params)
        return Response(result, status=status.HTTP_200_OK)
