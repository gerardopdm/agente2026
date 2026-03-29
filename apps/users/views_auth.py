"""
Vistas de autenticación JWT: login, refresh, me.
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from .serializers import UserMeSerializer


@extend_schema(tags=["Auth"])
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def me(request):
    """GET /auth/me/ — usuario autenticado."""
    serializer = UserMeSerializer(request.user)
    return Response(serializer.data)
