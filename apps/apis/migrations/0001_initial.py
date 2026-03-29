# Generated for Fase 5 — APIs y fuentes estructuradas

from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name="APIConnection",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(help_text="Nombre identificativo de la API (ej: Ventas, CRM)", max_length=128)),
                ("base_url", models.URLField(help_text="URL base sin barra final (ej: https://api.ejemplo.com/v1)", max_length=512)),
                ("auth_method", models.CharField(
                    choices=[
                        ("none", "Sin autenticación"),
                        ("bearer", "Bearer token"),
                        ("basic", "HTTP Basic (usuario:contraseña)"),
                        ("api_key_header", "API Key en cabecera"),
                    ],
                    default="none",
                    max_length=24,
                )),
                ("credentials_encrypted", models.TextField(
                    blank=True,
                    help_text="Credenciales cifradas: token Bearer, 'usuario:contraseña' para Basic, o API key para cabecera.",
                )),
                ("auth_header_name", models.CharField(
                    blank=True,
                    help_text="Nombre de la cabecera para API Key (ej: X-API-Key). Solo si auth_method=api_key_header.",
                    max_length=64,
                )),
                ("default_params", models.JSONField(
                    blank=True,
                    default=dict,
                    help_text="Parámetros por defecto (query o body) en formato JSON.",
                )),
                ("timeout_seconds", models.PositiveIntegerField(
                    blank=True,
                    default=30,
                    help_text="Timeout en segundos para las peticiones.",
                )),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "db_table": "apis_connection",
                "ordering": ["name"],
                "verbose_name": "Conexión API",
                "verbose_name_plural": "Conexiones API",
            },
        ),
    ]
