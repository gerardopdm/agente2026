"""
Carga de documentos por tipo: PDF, Word, TXT, CSV (Fase 3).
Devuelve listas de Document (LangChain) con metadata: source, page cuando aplique.
"""
import csv
from pathlib import Path
from typing import List

from langchain_core.documents import Document


def _safe_str(s) -> str:
    if s is None:
        return ""
    return str(s).strip()


def load_pdf(file_path: str) -> List[Document]:
    """Carga un PDF y devuelve un documento por página con metadata page."""
    from langchain_community.document_loaders import PyPDFLoader
    loader = PyPDFLoader(file_path)
    pages = loader.load()
    for i, doc in enumerate(pages):
        if not doc.metadata.get("page"):
            doc.metadata["page"] = i + 1
        doc.metadata["source"] = Path(file_path).name
    return pages


def load_docx(file_path: str) -> List[Document]:
    """Carga un Word .docx; un solo documento con metadata source."""
    from langchain_community.document_loaders import Docx2txtLoader
    loader = Docx2txtLoader(file_path)
    docs = loader.load()
    name = Path(file_path).name
    for doc in docs:
        doc.metadata.setdefault("source", name)
        doc.metadata.setdefault("page", None)
    return docs


def load_txt(file_path: str) -> List[Document]:
    """Carga texto plano."""
    from langchain_community.document_loaders import TextLoader
    loader = TextLoader(file_path, encoding="utf-8", autodetect_encoding=True)
    docs = loader.load()
    name = Path(file_path).name
    for doc in docs:
        doc.metadata.setdefault("source", name)
        doc.metadata.setdefault("page", None)
    return docs


def load_csv(file_path: str) -> List[Document]:
    """
    Carga CSV: cada fila como un documento con contenido en formato texto
    y metadata row_index. Incluye cabecera en el contenido para contexto.
    """
    from langchain_community.document_loaders import CSVLoader
    loader = CSVLoader(file_path=file_path, encoding="utf-8")
    docs = loader.load()
    name = Path(file_path).name
    for i, doc in enumerate(docs):
        doc.metadata.setdefault("source", name)
        doc.metadata.setdefault("page", None)
        doc.metadata["row_index"] = i + 1
    return docs


def load_document(file_path: str, doc_type: str) -> List[Document]:
    """
    Carga un archivo según doc_type y devuelve lista de Document.
    doc_type: pdf, docx, txt, csv.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"No existe el archivo: {file_path}")

    doc_type = (doc_type or "").lower().strip()
    if doc_type == "pdf":
        return load_pdf(file_path)
    if doc_type in ("docx", "word"):
        return load_docx(file_path)
    if doc_type == "txt":
        return load_txt(file_path)
    if doc_type == "csv":
        return load_csv(file_path)
    raise ValueError(f"Tipo de documento no soportado: {doc_type}")
