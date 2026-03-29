"""Serializers para la API de conversaciones (Fase 4)."""
from rest_framework import serializers
from .models import Conversation, Message


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ["id", "role", "content", "created_at", "metadata"]
        read_only_fields = fields


class ConversationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Conversation
        fields = ["id", "title", "created_at", "updated_at", "user"]
        read_only_fields = ["id", "created_at", "updated_at"]


class ConversationListSerializer(serializers.ModelSerializer):
    """Sin user en listado para no exponer de más."""
    class Meta:
        model = Conversation
        fields = ["id", "title", "created_at", "updated_at"]


class CreateConversationSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255, required=False, default="Nueva conversación", allow_blank=True)


class UpdateConversationSerializer(serializers.Serializer):
    """Para PATCH: solo título."""
    title = serializers.CharField(max_length=255, required=True, allow_blank=False)


class SendMessageSerializer(serializers.Serializer):
    content = serializers.CharField(required=True, allow_blank=False, max_length=16000)
    connection_id = serializers.IntegerField(required=False, allow_null=True)
    stream = serializers.BooleanField(default=False, required=False)
