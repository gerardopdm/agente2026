"""
Modelos para metadatos de documentos indexados (Fase 3).
La base vectorial (ChromaDB) almacena los fragmentos; aquí solo metadatos del documento.
"""
from django.db import models
from django.conf import settings


class IndexedDocument(models.Model):
    """Metadatos de un documento cargado e indexado en la base vectorial."""
    DOC_TYPE_PDF = "pdf"
    DOC_TYPE_DOCX = "docx"
    DOC_TYPE_TXT = "txt"
    DOC_TYPE_CSV = "csv"
    DOC_TYPE_CHOICES = [
        (DOC_TYPE_PDF, "PDF"),
        (DOC_TYPE_DOCX, "Word (.docx)"),
        (DOC_TYPE_TXT, "Texto plano"),
        (DOC_TYPE_CSV, "CSV"),
    ]

    STATUS_PENDING = "pending"
    STATUS_INDEXING = "indexing"
    STATUS_INDEXED = "indexed"
    STATUS_ERROR = "error"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pendiente"),
        (STATUS_INDEXING, "Indexando"),
        (STATUS_INDEXED, "Indexado"),
        (STATUS_ERROR, "Error"),
    ]

    name = models.CharField(max_length=255, help_text="Nombre del documento (p. ej. nombre del archivo)")
    doc_type = models.CharField(max_length=16, choices=DOC_TYPE_CHOICES)
    file = models.FileField(
        upload_to="rag_docs/%Y/%m/",
        blank=True,
        null=True,
        help_text="Archivo subido (opcional si se indexa desde ruta externa)",
    )
    status = models.CharField(
        max_length=16,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        db_index=True,
    )
    error_message = models.TextField(blank=True, help_text="Mensaje de error si status=error")
    chunk_count = models.PositiveIntegerField(default=0, help_text="Número de fragmentos indexados")

    # Estrategia de fragmentación
    CHUNK_STRATEGY_CHARACTERS = "characters"
    CHUNK_STRATEGY_MARKDOWN = "markdown_sections"
    CHUNK_STRATEGY_CHOICES = [
        (CHUNK_STRATEGY_CHARACTERS, "Por caracteres (tamaño y solapamiento)"),
        (CHUNK_STRATEGY_MARKDOWN, "Por secciones (encabezados Markdown)"),
    ]
    chunk_strategy = models.CharField(
        max_length=24,
        choices=CHUNK_STRATEGY_CHOICES,
        default=CHUNK_STRATEGY_CHARACTERS,
        help_text="Cómo se dividen los fragmentos al indexar.",
    )
    chunk_size = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Caracteres por fragmento (solo si estrategia=characters). Por defecto se usa RAG_CHUNK_SIZE.",
    )
    chunk_overlap = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Caracteres de solapamiento entre fragmentos (solo si estrategia=characters). Por defecto RAG_CHUNK_OVERLAP.",
    )

    uploaded_at = models.DateTimeField(auto_now_add=True)
    indexed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "rag_indexed_document"
        ordering = ["-uploaded_at"]
        verbose_name = "Documento indexado"
        verbose_name_plural = "Documentos indexados"

    def __str__(self):
        return f"{self.name} ({self.get_doc_type_display()}) — {self.get_status_display()}"
