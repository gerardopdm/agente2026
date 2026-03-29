# Generated for Fase 2 — Catálogo LLM

from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name="LLMConnection",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=128)),
                ("provider", models.CharField(choices=[("openai", "OpenAI"), ("anthropic", "Anthropic"), ("google", "Google Gemini"), ("groq", "Groq"), ("ollama", "Ollama")], max_length=32)),
                ("base_url", models.URLField(blank=True, help_text="Opcional; por defecto la URL oficial del proveedor.", max_length=512)),
                ("api_key_encrypted", models.TextField(blank=True, help_text="API key cifrada (Ollama puede dejarse vacío).")),
                ("default_model", models.CharField(help_text="Ej: gpt-4o-mini, claude-3-5-sonnet, llama3.2, etc.", max_length=128)),
                ("temperature", models.FloatField(blank=True, default=0.7)),
                ("max_tokens", models.PositiveIntegerField(blank=True, default=4096)),
                ("is_active", models.BooleanField(default=True)),
                ("is_default", models.BooleanField(default=False, help_text="Solo una conexión activa puede ser por defecto.")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "db_table": "llms_connection",
                "ordering": ["-is_default", "name"],
                "verbose_name": "Conexión LLM",
                "verbose_name_plural": "Conexiones LLM",
            },
        ),
    ]
