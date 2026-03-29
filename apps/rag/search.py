"""
Búsqueda RAG y formato de citas estable (Fase 3).
La herramienta/agente usará este formato para citar fuentes.
"""
from typing import List, Optional, Any
from dataclasses import dataclass


@dataclass
class RAGCitation:
    """Formato estable para una cita: documento, sección, página (si aplica)."""
    source: str       # nombre del documento
    section: str      # sección o etiqueta (p. ej. "Introducción")
    page: Optional[int] = None  # número de página si aplica
    content: str = ""  # fragmento de texto recuperado
    score: Optional[float] = None  # similitud si está disponible

    def to_dict(self) -> dict:
        d = {"source": self.source, "section": self.section, "content": self.content}
        if self.page is not None:
            d["page"] = self.page
        if self.score is not None:
            d["score"] = round(self.score, 4)
        return d

    def format_ref(self) -> str:
        """Referencia corta para insertar en texto: [Fuente: nombre, p. X]"""
        ref = f"Fuente: {self.source}"
        if self.section:
            ref += f", {self.section}"
        if self.page is not None:
            ref += f", p. {self.page}"
        return f"[{ref}]"


def search_rag(
    query: str,
    k: int = 5,
    filter_document_ids: Optional[List[int]] = None,
) -> tuple[List[dict], List[RAGCitation]]:
    """
    Busca en la base vectorial y devuelve fragmentos y citas en formato estable.
    - query: pregunta o términos de búsqueda.
    - k: número máximo de fragmentos a devolver.
    - filter_document_ids: opcional; solo fragmentos de estos documentos.
    Returns:
        (fragments, citations): lista de dict con content + metadata, y lista de RAGCitation.
    """
    from .vector_store import get_vector_store

    COLLECTION_NAME = "rag_documents"
    store = get_vector_store(COLLECTION_NAME)

    # Búsqueda por similitud; con filtro si se especifica
    filter_dict = None
    if filter_document_ids:
        filter_dict = {"document_id": {"$in": [str(i) for i in filter_document_ids]}}

    if filter_dict:
        results = store.similarity_search_with_score(
            query, k=k, filter=filter_dict
        )
    else:
        results = store.similarity_search_with_score(query, k=k)

    fragments = []
    citations = []
    for i, (doc, score) in enumerate(results):
        meta = doc.metadata or {}
        source = meta.get("source", "Documento")
        section = meta.get("section", "")
        page = meta.get("page")
        if page is not None:
            try:
                page = int(page)
            except (TypeError, ValueError):
                page = None
        frag = {
            "content": doc.page_content,
            "metadata": {
                "source": source,
                "section": section,
                "page": page,
                "document_id": meta.get("document_id"),
            },
        }
        fragments.append(frag)
        # Chroma devuelve distancia (menor = más similar). Convertir a similitud 0-1 para la UI.
        raw = float(score) if score is not None else None
        similarity = None
        if raw is not None:
            # Distancia coseno en [0, 2]; similitud = 1 - distance/2
            similarity = max(0.0, min(1.0, 1.0 - raw / 2.0))
        citation = RAGCitation(
            source=source,
            section=section,
            page=page,
            content=doc.page_content,
            score=similarity,
        )
        citations.append(citation)

    return fragments, citations


def search_rag_simple(query: str, k: int = 5) -> List[RAGCitation]:
    """Atajo: solo devuelve la lista de citas (para la tool del agente)."""
    _, citations = search_rag(query, k=k)
    return citations
