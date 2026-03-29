"""
Acceso a ChromaDB y embeddings (Fase 3).
Proporciona el almacén vectorial persistente y el modelo de embeddings configurable.
"""
from pathlib import Path

from django.conf import settings


def get_embedding_model():
    """
    Devuelve el modelo de embeddings configurado (OpenAI por defecto).
    Usa OPENAI_API_KEY de settings.
    """
    from langchain_openai import OpenAIEmbeddings
    api_key = getattr(settings, "OPENAI_API_KEY", None) or ""
    return OpenAIEmbeddings(
        model="text-embedding-3-small",
        openai_api_key=api_key or None,
    )


def get_chroma_path() -> Path:
    """Ruta persistente de ChromaDB."""
    path = Path(getattr(settings, "CHROMA_PERSIST_DIR", ""))
    if not path:
        path = Path(settings.BASE_DIR) / "chroma_data"
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_vector_store(collection_name: str = "rag_documents"):
    """
    Devuelve una instancia de Chroma (LangChain) persistente.
    collection_name: nombre de la colección (por defecto "rag_documents").
    """
    from langchain_chroma import Chroma

    persist_dir = str(get_chroma_path())
    embedding = get_embedding_model()
    return Chroma(
        collection_name=collection_name,
        embedding_function=embedding,
        persist_directory=persist_dir,
    )


def get_vector_store_connection():
    """
    Cliente ChromaDB directo (para eliminar por document_id, etc.).
    """
    import chromadb
    persist_dir = str(get_chroma_path())
    return chromadb.PersistentClient(path=persist_dir)
