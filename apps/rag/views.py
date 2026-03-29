"""
Endpoints RAG (Fase 3): query, upload, reindex.
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter

from .models import IndexedDocument
from .search import search_rag, RAGCitation
from .ingest import (
    index_document,
    reindex_document,
    delete_document_from_vector_store,
    get_document_chunks,
)
from .serializers import IndexedDocumentSerializer, RAGQuerySerializer


@extend_schema(
    tags=["RAG"],
    request=RAGQuerySerializer,
    responses={200: {"description": "Fragmentos y fuentes; opcionalmente respuesta generada."}},
)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def rag_query(request: Request):
    """
    POST /api/rag/query
    Consulta la base vectorial. Devuelve fragmentos relevantes y fuentes (citas).
    Opcional: generate_answer=true para respuesta generada por LLM con esos fragmentos.
    """
    ser = RAGQuerySerializer(data=request.data)
    if not ser.is_valid():
        return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)

    query = ser.validated_data["query"].strip()
    k = ser.validated_data.get("k", 5)
    document_ids = ser.validated_data.get("document_ids")
    generate_answer = ser.validated_data.get("generate_answer", False)

    try:
        fragments, citations = search_rag(query, k=k, filter_document_ids=document_ids)
    except Exception as e:
        return Response(
            {"error": f"Error en búsqueda RAG: {str(e)}"},
            status=status.HTTP_502_BAD_GATEWAY,
        )

    sources = [c.to_dict() for c in citations]
    payload = {"fragments": fragments, "sources": sources}

    if generate_answer and fragments:
        # Pipeline RAG simple: construir contexto y llamar al LLM por defecto
        try:
            from apps.llms.models import LLMConnection
            from apps.llms.factory import get_chat_model
            connection = LLMConnection.objects.filter(is_active=True, is_default=True).first()
            if connection:
                context = "\n\n".join(
                    f"[{c.source}" + (f", p. {c.page}" if c.page is not None else "") + "]\n" + c.content
                    for c in citations
                )
                prompt = f"""Basándote únicamente en los siguientes fragmentos de documentos, responde la pregunta del usuario.
Si la información no está en los fragmentos, di que no tienes esa información.
Incluye referencias a las fuentes (documento, página) cuando cites.

Fragmentos:
{context}

Pregunta: {query}

Respuesta:"""
                chat = get_chat_model(connection)
                response = chat.invoke(prompt)
                text = response.content if hasattr(response, "content") else str(response)
                payload["generated_answer"] = text
            else:
                payload["generated_answer"] = None
        except Exception as e:
            payload["generated_answer"] = None
            payload["generated_answer_error"] = str(e)

    return Response(payload)


def _parse_chunk_options(data) -> dict:
    """Extrae chunk_strategy, chunk_size, chunk_overlap de request.data."""
    strategy = (data.get("chunk_strategy") or "").strip().lower()
    if strategy not in (IndexedDocument.CHUNK_STRATEGY_CHARACTERS, IndexedDocument.CHUNK_STRATEGY_MARKDOWN):
        strategy = IndexedDocument.CHUNK_STRATEGY_CHARACTERS
    size = data.get("chunk_size")
    overlap = data.get("chunk_overlap")
    if size is not None and size != "":
        try:
            size = int(size)
            if size < 100:
                size = None
        except (TypeError, ValueError):
            size = None
    else:
        size = None
    if overlap is not None and overlap != "":
        try:
            overlap = int(overlap)
            if overlap < 0:
                overlap = None
        except (TypeError, ValueError):
            overlap = None
    else:
        overlap = None
    return {"chunk_strategy": strategy, "chunk_size": size, "chunk_overlap": overlap}


@extend_schema(
    tags=["RAG"],
    request={
        "multipart/form-data": {
            "type": "object",
            "properties": {
                "file": {"type": "string", "format": "binary"},
                "name": {"type": "string", "description": "Nombre del documento (opcional; por defecto nombre del archivo)."},
                "doc_type": {"type": "string", "enum": ["pdf", "docx", "txt", "csv"], "description": "Tipo de documento."},
                "chunk_strategy": {"type": "string", "enum": ["characters", "markdown_sections"]},
                "chunk_size": {"type": "integer", "description": "Caracteres por fragmento (solo si chunk_strategy=characters)."},
                "chunk_overlap": {"type": "integer", "description": "Solapamiento en caracteres (solo si chunk_strategy=characters)."},
            },
            "required": ["file"],
        }
    },
    responses={201: IndexedDocumentSerializer, 400: {"description": "Datos inválidos."}},
)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def rag_upload(request: Request):
    """
    POST /api/rag/upload
    Sube un documento y lo indexa (PDF, Word, TXT, CSV).
    Opcional: chunk_strategy (characters | markdown_sections), chunk_size, chunk_overlap.
    """
    file_obj = request.FILES.get("file")
    if not file_obj:
        return Response(
            {"error": "Se requiere el campo 'file' con el archivo."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    name = (request.data.get("name") or file_obj.name or "documento").strip()[:255]
    doc_type = (request.data.get("doc_type") or "").strip().lower()
    if not doc_type:
        # Inferir por extensión
        ext = (file_obj.name or "").split(".")[-1].lower()
        mapping = {"pdf": "pdf", "docx": "docx", "doc": "docx", "txt": "txt", "csv": "csv"}
        doc_type = mapping.get(ext, "txt")
    if doc_type not in ("pdf", "docx", "txt", "csv"):
        return Response(
            {"error": "doc_type debe ser pdf, docx, txt o csv."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    chunk_opts = _parse_chunk_options(request.data)

    doc_record = IndexedDocument(
        name=name,
        doc_type=doc_type,
        file=file_obj,
        status=IndexedDocument.STATUS_PENDING,
        chunk_strategy=chunk_opts["chunk_strategy"],
        chunk_size=chunk_opts["chunk_size"],
        chunk_overlap=chunk_opts["chunk_overlap"],
    )
    doc_record.save()

    try:
        index_document(doc_record)
    except Exception as e:
        err_msg = str(e)
        # Guía clara cuando falla la API key de OpenAI (embeddings)
        if "401" in err_msg or "invalid_api_key" in err_msg or "Incorrect API key" in err_msg:
            err_msg = (
                "Clave de OpenAI inválida o no configurada. "
                "Configura OPENAI_API_KEY en el archivo .env del proyecto con una API key válida de "
                "https://platform.openai.com/account/api-keys (usa una API key estándar, no de proyecto). "
                "Reinicia el servidor después de cambiar .env. Detalle: " + err_msg
            )
        return Response(
            {"error": f"Error al indexar: {err_msg}", "document_id": doc_record.pk},
            status=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )

    serializer = IndexedDocumentSerializer(doc_record)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema(
    tags=["RAG"],
    parameters=[OpenApiParameter("id", int, OpenApiParameter.PATH, description="ID del documento.")],
    responses={200: IndexedDocumentSerializer, 404: {"description": "Documento no encontrado."}},
)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def rag_reindex(request: Request, pk: int):
    """
    POST /api/rag/documents/<id>/reindex/
    Reindexa el documento (elimina fragmentos previos y vuelve a indexar).
    """
    try:
        doc_record = IndexedDocument.objects.get(pk=pk)
    except IndexedDocument.DoesNotExist:
        return Response(
            {"error": "Documento no encontrado."},
            status=status.HTTP_404_NOT_FOUND,
        )

    try:
        reindex_document(doc_record)
    except Exception as e:
        return Response(
            {"error": f"Error al reindexar: {str(e)}"},
            status=status.HTTP_502_BAD_GATEWAY,
        )

    serializer = IndexedDocumentSerializer(doc_record)
    return Response(serializer.data)


@extend_schema(
    tags=["RAG"],
    parameters=[OpenApiParameter("id", int, OpenApiParameter.PATH, description="ID del documento.")],
    responses={204: {"description": "Documento eliminado."}, 404: {"description": "Documento no encontrado."}},
)
@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def rag_document_delete(request: Request, pk: int):
    """
    DELETE /api/rag/documents/<id>/
    Elimina el documento del índice y de la base de datos.
    """
    try:
        doc_record = IndexedDocument.objects.get(pk=pk)
    except IndexedDocument.DoesNotExist:
        return Response(
            {"error": "Documento no encontrado."},
            status=status.HTTP_404_NOT_FOUND,
        )
    delete_document_from_vector_store(doc_record.pk)
    if doc_record.file:
        doc_record.file.delete(save=False)
    doc_record.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema(
    tags=["RAG"],
    responses={200: IndexedDocumentSerializer(many=True)},
)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def rag_document_list(request: Request):
    """GET /api/rag/documents/ — Lista documentos indexados."""
    docs = IndexedDocument.objects.all()
    serializer = IndexedDocumentSerializer(docs, many=True)
    return Response(serializer.data)


@extend_schema(
    tags=["RAG"],
    parameters=[OpenApiParameter("id", int, OpenApiParameter.PATH, description="ID del documento.")],
    responses={
        200: {"description": "Lista de fragmentos del documento."},
        404: {"description": "Documento no encontrado."},
    },
)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def rag_document_chunks(request: Request, pk: int):
    """GET /api/rag/documents/<id>/chunks/ — Lista los fragmentos (chunks) del documento."""
    try:
        doc_record = IndexedDocument.objects.get(pk=pk)
    except IndexedDocument.DoesNotExist:
        return Response(
            {"error": "Documento no encontrado."},
            status=status.HTTP_404_NOT_FOUND,
        )
    chunks = get_document_chunks(doc_record.pk)
    return Response({"document_id": pk, "document_name": doc_record.name, "chunks": chunks})
