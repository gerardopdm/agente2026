# Generated migration: borrado lógico en Conversation.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("conversations", "0001_phase4_conversation_message"),
    ]

    operations = [
        migrations.AddField(
            model_name="conversation",
            name="deleted_at",
            field=models.DateTimeField(blank=True, help_text="Borrado lógico; si no es null, no se lista ni se puede abrir.", null=True),
        ),
    ]
