"""
Pipeline de ingesta: cargar archivo → fragmentar → embedir → guardar en Chroma + metadatos (Fase 3).
Soporta fragmentación por caracteres (tamaño/solapamiento) o por secciones Markdown.
"""
from django.conf import settings
from django.utils import timezone
from langchain_core.documents import Document

from .models import IndexedDocument
from .loaders import load_document
from .vector_store import get_vector_store, get_vector_store_connection


COLLECTION_NAME = "rag_documents"
CHUNK_SIZE = getattr(settings, "RAG_CHUNK_SIZE", 1000)
CHUNK_OVERLAP = getattr(settings, "RAG_CHUNK_OVERLAP", 200)

# Encabezados Markdown para fragmentar por secciones (# ## ###)
MARKDOWN_HEADERS = [("#", "Header 1"), ("##", "Header 2"), ("###", "Header 3")]


def _section_from_headers(metadata: dict) -> str:
    """Construye una cadena de sección a partir de metadatos Header 1, Header 2, etc."""
    parts = []
    for i in range(1, 4):
        key = f"Header {i}"
        if key in metadata and metadata[key]:
            parts.append(metadata[key].strip())
    return " › ".join(parts) if parts else ""


def get_text_splitter(doc_record: IndexedDocument):
    """
    Devuelve el splitter según la estrategia del documento.
    - characters: RecursiveCharacterTextSplitter con chunk_size y chunk_overlap.
    - markdown_sections: MarkdownHeaderTextSplitter (se usa en split_documents_by_strategy).
    """
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    size = doc_record.chunk_size if doc_record.chunk_size is not None else CHUNK_SIZE
    overlap = doc_record.chunk_overlap if doc_record.chunk_overlap is not None else CHUNK_OVERLAP
    return RecursiveCharacterTextSplitter(
        chunk_size=size,
        chunk_overlap=overlap,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""],
    )


def _split_by_markdown_sections(raw_docs: list[Document], doc_record: IndexedDocument) -> list[Document]:
    """Fragmenta los documentos por encabezados Markdown (# ## ###). Cada fragmento lleva la sección en metadata."""
    from langchain_text_splitters import MarkdownHeaderTextSplitter

    splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=MARKDOWN_HEADERS,
        strip_headers=True,
    )
    chunks = []
    for doc in raw_docs:
        text = doc.page_content
        if not text.strip():
            continue
        try:
            sub_docs = splitter.split_text(text)
        except Exception:
            # Si falla (p. ej. no es markdown), tratamos todo el contenido como un solo fragmento
            sub_docs = [Document(page_content=text, metadata=doc.metadata.copy())]
        for sub in sub_docs:
            meta = doc.metadata.copy()
            if hasattr(sub, "metadata") and sub.metadata:
                section = _section_from_headers(sub.metadata)
                meta["section"] = section
            else:
                meta.setdefault("section", "")
            if hasattr(sub, "page_content"):
                content = sub.page_content
            else:
                content = str(sub)
            chunks.append(Document(page_content=content, metadata=meta))
    return chunks


def _prepare_metadata_for_chroma(doc_id: int, source: str, page=None, section: str = ""):
    """Metadatos que Chroma acepta (strings)."""
    meta = {
        "document_id": str(doc_id),
        "source": source or "",
        "section": section or "",
    }
    if page is not None:
        meta["page"] = str(page)
    return meta


def index_document(doc_record: IndexedDocument) -> None:
    """
    Indexa un IndexedDocument: lee el archivo, fragmenta, genera embeddings y guarda en Chroma.
    Actualiza doc_record (status, chunk_count, indexed_at, error_message).
    """
    if not doc_record.file:
        doc_record.status = IndexedDocument.STATUS_ERROR
        doc_record.error_message = "No hay archivo asociado."
        doc_record.save(update_fields=["status", "error_message", "updated_at"])
        return

    file_path = doc_record.file.path
    doc_record.status = IndexedDocument.STATUS_INDEXING
    doc_record.save(update_fields=["status", "updated_at"])

    try:
        raw_docs = load_document(file_path, doc_record.doc_type)
        if not raw_docs:
            doc_record.status = IndexedDocument.STATUS_INDEXED
            doc_record.chunk_count = 0
            doc_record.indexed_at = timezone.now()
            doc_record.error_message = ""
            doc_record.save(update_fields=["status", "chunk_count", "indexed_at", "error_message", "updated_at"])
            return

        # Añadir document_id y source a cada documento
        for d in raw_docs:
            d.metadata["document_id"] = doc_record.pk
            d.metadata.setdefault("source", doc_record.name)

        if doc_record.chunk_strategy == IndexedDocument.CHUNK_STRATEGY_MARKDOWN:
            chunks = _split_by_markdown_sections(raw_docs, doc_record)
        else:
            splitter = get_text_splitter(doc_record)
            chunks = splitter.split_documents(raw_docs)

        if not chunks:
            doc_record.status = IndexedDocument.STATUS_INDEXED
            doc_record.chunk_count = 0
            doc_record.indexed_at = timezone.now()
            doc_record.error_message = ""
            doc_record.save(update_fields=["status", "chunk_count", "indexed_at", "error_message", "updated_at"])
            return

        # Metadatos para Chroma (solo tipos que Chroma acepta)
        ids = []
        metadatas = []
        for i, chunk in enumerate(chunks):
            ids.append(f"doc_{doc_record.pk}_chunk_{i}")
            meta = {
                "document_id": str(doc_record.pk),
                "source": chunk.metadata.get("source", doc_record.name),
                "section": chunk.metadata.get("section", ""),
            }
            if chunk.metadata.get("page") is not None:
                meta["page"] = str(chunk.metadata["page"])
            metadatas.append(meta)
        contents = [c.page_content for c in chunks]

        vector_store = get_vector_store(COLLECTION_NAME)
        # LangChain Chroma add_texts con ids y metadatas
        vector_store.add_texts(
            texts=contents,
            metadatas=metadatas,
            ids=ids,
        )

        doc_record.status = IndexedDocument.STATUS_INDEXED
        doc_record.chunk_count = len(chunks)
        doc_record.indexed_at = timezone.now()
        doc_record.error_message = ""
        doc_record.save(update_fields=["status", "chunk_count", "indexed_at", "error_message", "updated_at"])

    except Exception as e:
        doc_record.status = IndexedDocument.STATUS_ERROR
        doc_record.error_message = str(e)[:2000]
        doc_record.save(update_fields=["status", "error_message", "updated_at"])
        raise


def delete_document_from_vector_store(document_id: int) -> None:
    """Elimina de Chroma todos los fragmentos asociados a un document_id."""
    client = get_vector_store_connection()
    coll = client.get_or_create_collection(COLLECTION_NAME)
    # Chroma permite where={"document_id": str(document_id)}
    try:
        coll.delete(where={"document_id": str(document_id)})
    except Exception:
        pass


def reindex_document(doc_record: IndexedDocument) -> None:
    """Elimina fragmentos previos del documento en Chroma y vuelve a indexar."""
    delete_document_from_vector_store(doc_record.pk)
    index_document(doc_record)


def get_document_chunks(document_id: int) -> list[dict]:
    """
    Devuelve todos los fragmentos (chunks) de un documento desde Chroma.
    Cada elemento: {"index": int, "content": str, "page": int | None, "section": str}.
    """
    client = get_vector_store_connection()
    coll = client.get_or_create_collection(COLLECTION_NAME)
    try:
        result = coll.get(
            where={"document_id": str(document_id)},
            include=["documents", "metadatas"],
        )
    except Exception:
        return []

    documents = result.get("documents") or []
    metadatas = result.get("metadatas") or []
    ids = result.get("ids") or []

    out = []
    for i, (doc_id, content, meta) in enumerate(zip(ids, documents, metadatas)):
        meta = meta or {}
        page = meta.get("page")
        if page is not None:
            try:
                page = int(page)
            except (TypeError, ValueError):
                page = None
        out.append({
            "index": i + 1,
            "chunk_id": doc_id,
            "content": content or "",
            "page": page,
            "section": meta.get("section") or "",
        })
    # Ordenar por chunk_id para mantener orden doc_X_chunk_0, doc_X_chunk_1, ...
    out.sort(key=lambda x: x["chunk_id"])
    for i, item in enumerate(out, 1):
        item["index"] = i
    return out
