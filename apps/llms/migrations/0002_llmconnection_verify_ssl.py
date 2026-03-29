# Generated for Fase 2 — opción SSL en conexiones

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("llms", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="llmconnection",
            name="verify_ssl",
            field=models.BooleanField(
                default=True,
                help_text="Verificar certificado SSL (desactivar solo para servidores con certificado autofirmado o CA interna).",
            ),
        ),
    ]
