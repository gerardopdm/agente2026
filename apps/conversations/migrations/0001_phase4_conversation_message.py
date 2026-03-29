# Fase 4 — Modelos Conversation y Message

from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Conversation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(blank=True, default="Nueva conversación", max_length=255)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("user", models.ForeignKey(on_delete=models.deletion.CASCADE, related_name="conversations", to=settings.AUTH_USER_MODEL)),
            ],
            options={
                "db_table": "conversations_conversation",
                "ordering": ["-updated_at"],
                "verbose_name": "Conversación",
                "verbose_name_plural": "Conversaciones",
            },
        ),
        migrations.CreateModel(
            name="Message",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("role", models.CharField(choices=[("user", "Usuario"), ("assistant", "Asistente"), ("system", "Sistema")], max_length=16)),
                ("content", models.TextField()),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("metadata", models.JSONField(blank=True, default=dict)),
                ("conversation", models.ForeignKey(on_delete=models.deletion.CASCADE, related_name="messages", to="conversations.conversation")),
            ],
            options={
                "db_table": "conversations_message",
                "ordering": ["created_at"],
                "verbose_name": "Mensaje",
                "verbose_name_plural": "Mensajes",
            },
        ),
    ]
