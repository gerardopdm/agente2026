# Generated for Fase 3 — RAG y base vectorial

from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name="IndexedDocument",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(help_text="Nombre del documento (p. ej. nombre del archivo)", max_length=255)),
                ("doc_type", models.CharField(choices=[("pdf", "PDF"), ("docx", "Word (.docx)"), ("txt", "Texto plano"), ("csv", "CSV")], max_length=16)),
                ("file", models.FileField(blank=True, help_text="Archivo subido (opcional si se indexa desde ruta externa)", null=True, upload_to="rag_docs/%Y/%m/")),
                ("status", models.CharField(choices=[("pending", "Pendiente"), ("indexing", "Indexando"), ("indexed", "Indexado"), ("error", "Error")], db_index=True, default="pending", max_length=16)),
                ("error_message", models.TextField(blank=True, help_text="Mensaje de error si status=error")),
                ("chunk_count", models.PositiveIntegerField(default=0, help_text="Número de fragmentos indexados")),
                ("uploaded_at", models.DateTimeField(auto_now_add=True)),
                ("indexed_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "db_table": "rag_indexed_document",
                "ordering": ["-uploaded_at"],
                "verbose_name": "Documento indexado",
                "verbose_name_plural": "Documentos indexados",
            },
        ),
    ]
