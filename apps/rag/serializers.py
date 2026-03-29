"""Serializers para la API RAG (Fase 3)."""
from rest_framework import serializers
from .models import IndexedDocument


class IndexedDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = IndexedDocument
        fields = [
            "id", "name", "doc_type", "status", "error_message",
            "chunk_count", "chunk_strategy", "chunk_size", "chunk_overlap",
            "uploaded_at", "indexed_at", "created_at", "updated_at",
        ]
        read_only_fields = fields


class RAGQuerySerializer(serializers.Serializer):
    query = serializers.CharField(required=True, allow_blank=False, max_length=2000)
    k = serializers.IntegerField(default=5, min_value=1, max_value=20, required=False)
    document_ids = serializers.ListField(
        child=serializers.IntegerField(min_value=1),
        required=False,
        allow_null=True,
        help_text="Filtrar solo por estos IDs de documento.",
    )
    generate_answer = serializers.BooleanField(
        default=False,
        required=False,
        help_text="Si true, genera una respuesta con LLM usando los fragmentos (pipeline RAG simple).",
    )


class RAGQueryResponseSerializer(serializers.Serializer):
    fragments = serializers.ListField(child=serializers.DictField())
    sources = serializers.ListField(child=serializers.DictField(), help_text="Citas en formato estable.")
    generated_answer = serializers.CharField(required=False, allow_null=True)
