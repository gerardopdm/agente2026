# Generated — opciones de fragmentación por documento

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("rag", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="indexeddocument",
            name="chunk_strategy",
            field=models.CharField(
                choices=[
                    ("characters", "Por caracteres (tamaño y solapamiento)"),
                    ("markdown_sections", "Por secciones (encabezados Markdown)"),
                ],
                default="characters",
                help_text="Cómo se dividen los fragmentos al indexar.",
                max_length=24,
            ),
        ),
        migrations.AddField(
            model_name="indexeddocument",
            name="chunk_size",
            field=models.PositiveIntegerField(
                blank=True,
                help_text="Caracteres por fragmento (solo si estrategia=characters). Por defecto se usa RAG_CHUNK_SIZE.",
                null=True,
            ),
        ),
        migrations.AddField(
            model_name="indexeddocument",
            name="chunk_overlap",
            field=models.PositiveIntegerField(
                blank=True,
                help_text="Caracteres de solapamiento entre fragmentos (solo si estrategia=characters). Por defecto RAG_CHUNK_OVERLAP.",
                null=True,
            ),
        ),
    ]
