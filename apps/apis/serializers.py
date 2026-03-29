"""
Serializers para conexiones API (Fase 5).
Las credenciales no se exponen en lectura; solo se aceptan en create/update (write-only).
"""
from rest_framework import serializers

from .models import APIConnection


class APIConnectionSerializer(serializers.ModelSerializer):
    """Serializer de solo lectura para list/detail (sin credenciales)."""
    class Meta:
        model = APIConnection
        fields = [
            "id",
            "name",
            "base_url",
            "auth_method",
            "auth_header_name",
            "default_params",
            "timeout_seconds",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class APIConnectionCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer para crear/actualizar; acepta credenciales en claro (write-only)."""
    credentials = serializers.CharField(
        required=False,
        write_only=True,
        allow_blank=True,
        help_text="Token, 'usuario:contraseña' o API key. Opcional en update (dejar en blanco para no cambiar).",
    )

    class Meta:
        model = APIConnection
        fields = [
            "id",
            "name",
            "base_url",
            "auth_method",
            "auth_header_name",
            "credentials",
            "default_params",
            "timeout_seconds",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def create(self, validated_data):
        credentials = validated_data.pop("credentials", None)
        obj = APIConnection.objects.create(**validated_data)
        if credentials is not None and credentials != "":
            obj.set_credentials(credentials)
            obj.save()
        return obj

    def update(self, instance, validated_data):
        credentials = validated_data.pop("credentials", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if credentials is not None and credentials != "":
            instance.set_credentials(credentials)
        instance.save()
        return instance
