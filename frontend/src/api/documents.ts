/**
 * API RAG documentos — listar, subir, reindexar, eliminar (Fase 3).
 * Requisitos backend: Objetivo 1, RF-02, RF-10.
 */

const BASE = "";

export type DocStatus = "pending" | "indexing" | "indexed" | "error";
export type DocType = "pdf" | "docx" | "txt" | "csv";

/** Estrategia de fragmentación al indexar */
export type ChunkStrategy = "characters" | "markdown_sections";

export interface IndexedDocument {
  id: number;
  name: string;
  doc_type: DocType;
  status: DocStatus;
  error_message: string;
  chunk_count: number;
  chunk_strategy: ChunkStrategy;
  chunk_size: number | null;
  chunk_overlap: number | null;
  uploaded_at: string;
  indexed_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface ChunkOptions {
  chunk_strategy?: ChunkStrategy;
  chunk_size?: number | null;
  chunk_overlap?: number | null;
}

export async function listDocuments(
  accessToken: string
): Promise<IndexedDocument[]> {
  const res = await fetch(`${BASE}/api/rag/documents/`, {
    headers: { Authorization: `Bearer ${accessToken}` },
    credentials: "include",
  });
  if (!res.ok) throw new Error("Error al listar documentos");
  return res.json();
}

export async function uploadDocument(
  accessToken: string,
  file: File,
  name?: string,
  docType?: DocType,
  chunkOptions?: ChunkOptions
): Promise<IndexedDocument> {
  const form = new FormData();
  form.append("file", file);
  if (name) form.append("name", name);
  if (docType) form.append("doc_type", docType);
  if (chunkOptions?.chunk_strategy) form.append("chunk_strategy", chunkOptions.chunk_strategy);
  if (chunkOptions?.chunk_size != null)
    form.append("chunk_size", String(chunkOptions.chunk_size));
  if (chunkOptions?.chunk_overlap != null)
    form.append("chunk_overlap", String(chunkOptions.chunk_overlap));

  const res = await fetch(`${BASE}/api/rag/upload/`, {
    method: "POST",
    headers: { Authorization: `Bearer ${accessToken}` },
    body: form,
    credentials: "include",
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error((data as { error?: string }).error || `Error ${res.status}`);
  return data as IndexedDocument;
}

export async function reindexDocument(
  accessToken: string,
  documentId: number
): Promise<IndexedDocument> {
  const res = await fetch(`${BASE}/api/rag/documents/${documentId}/reindex/`, {
    method: "POST",
    headers: { Authorization: `Bearer ${accessToken}` },
    credentials: "include",
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error((data as { error?: string }).error || "Error al reindexar");
  return data as IndexedDocument;
}

export async function deleteDocument(
  accessToken: string,
  documentId: number
): Promise<void> {
  const res = await fetch(`${BASE}/api/rag/documents/${documentId}/`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${accessToken}` },
    credentials: "include",
  });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new Error((data as { error?: string }).error || "Error al eliminar");
  }
}

export interface DocumentChunk {
  index: number;
  chunk_id: string;
  content: string;
  page: number | null;
  section: string;
}

export interface DocumentChunksResponse {
  document_id: number;
  document_name: string;
  chunks: DocumentChunk[];
}

export async function getDocumentChunks(
  accessToken: string,
  documentId: number
): Promise<DocumentChunksResponse> {
  const res = await fetch(`${BASE}/api/rag/documents/${documentId}/chunks/`, {
    headers: { Authorization: `Bearer ${accessToken}` },
    credentials: "include",
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error((data as { error?: string }).error || "Error al cargar fragmentos");
  return data as DocumentChunksResponse;
}

export const DOC_TYPE_LABELS: Record<DocType, string> = {
  pdf: "PDF",
  docx: "Word",
  txt: "Texto",
  csv: "CSV",
};

export const STATUS_LABELS: Record<DocStatus, string> = {
  pending: "En cola",
  indexing: "Indexando",
  indexed: "Listo",
  error: "Error",
};
