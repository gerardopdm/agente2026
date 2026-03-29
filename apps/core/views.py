"""
Vistas core: health check y API root.
"""
from django.conf import settings
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


@extend_schema(tags=["Core"])
@api_view(["GET"])
@permission_classes([AllowAny])
def health(request):
    """GET /health — comprobación de estado del servicio."""
    return Response({
        "status": "ok",
        "version": getattr(settings, "API_VERSION", "1.0.0"),
    })
