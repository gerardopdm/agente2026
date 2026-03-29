# Generated for system prompt global editable desde /admin

from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name="GlobalAgentConfig",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                (
                    "system_prompt",
                    models.TextField(
                        blank=True,
                        default="",
                        help_text="Instrucciones de sistema globales para el agente. Se anteponen a APIs y gráficas.",
                    ),
                ),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "verbose_name": "Configuración global del agente",
                "verbose_name_plural": "Configuración global del agente",
            },
        ),
    ]
