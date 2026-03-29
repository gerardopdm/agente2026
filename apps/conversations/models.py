"""
Modelos de conversación y mensajes (Fase 4).
Persistencia por sesión (RF-01); rol, contenido, timestamp y metadatos.
"""
from django.conf import settings
from django.db import models


class Conversation(models.Model):
    """Sesión de conversación con el agente. Una conversación agrupa mensajes en orden."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="conversations",
    )
    title = models.CharField(max_length=255, blank=True, default="Nueva conversación")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True, help_text="Borrado lógico; si no es null, no se lista ni se puede abrir.")

    class Meta:
        db_table = "conversations_conversation"
        ordering = ["-updated_at"]
        verbose_name = "Conversación"
        verbose_name_plural = "Conversaciones"

    def __str__(self):
        return f"{self.title or 'Conversación'} ({self.user_id})"


class Message(models.Model):
    """Un mensaje dentro de una conversación (usuario o asistente)."""
    ROLE_USER = "user"
    ROLE_ASSISTANT = "assistant"
    ROLE_SYSTEM = "system"
    ROLE_CHOICES = [
        (ROLE_USER, "Usuario"),
        (ROLE_ASSISTANT, "Asistente"),
        (ROLE_SYSTEM, "Sistema"),
    ]

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages",
    )
    role = models.CharField(max_length=16, choices=ROLE_CHOICES)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    # Metadatos: citas RAG, herramientas usadas, etc. (JSON)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "conversations_message"
        ordering = ["created_at"]
        verbose_name = "Mensaje"
        verbose_name_plural = "Mensajes"

    def __str__(self):
        return f"{self.get_role_display()}: {self.content[:50]}..."
