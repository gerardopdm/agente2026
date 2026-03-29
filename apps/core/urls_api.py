"""
API root y rutas bajo /api/
"""
from django.urls import path
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response


@extend_schema(tags=["API"])
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def api_root(request):
    """Raíz de la API: versión y enlaces."""
    return Response({
        "version": "1.0.0",
        "endpoints": {
            "schema": "/api/schema/",
            "swagger": "/api/schema/swagger/",
            "auth_me": "/auth/me/",
            "test_llm": "/api/chat/test-llm/",
            "conversations": "/api/conversations/",
            "rag": "/api/rag/query/",
            "api_connections": "/api/apis/connections/",
        },
    })


urlpatterns = [
    path("", api_root),
]
