import { useEffect, useState, useCallback } from "react";
import { useAuth } from "../auth/AuthContext";
import {
  listDocuments,
  uploadDocument,
  reindexDocument,
  deleteDocument,
  getDocumentChunks,
  DOC_TYPE_LABELS,
  STATUS_LABELS,
  type IndexedDocument,
  type DocStatus,
  type DocType,
  type DocumentChunk,
  type ChunkStrategy,
  type ChunkOptions,
} from "../api/documents";
import { MarkdownContent } from "../components/MarkdownContent";

const ALLOWED_TYPES: DocType[] = ["pdf", "docx", "txt", "csv"];
const ACCEPT = ".pdf,.docx,.doc,.txt,.csv";

function formatDate(s: string | null) {
  if (!s) return "—";
  try {
    return new Date(s).toLocaleString("es");
  } catch {
    return s;
  }
}

function StatusBadge({ status }: { status: DocStatus }) {
  const styles: Record<DocStatus, string> = {
    pending: "bg-amber-100 text-amber-800 border-amber-200",
    indexing: "bg-amber-50 text-amber-700 border-amber-200",
    indexed: "bg-emerald-100 text-emerald-800 border-emerald-200",
    error: "bg-red-100 text-red-800 border-red-200",
  };
  return (
    <span
      className={`px-2 py-1 text-xs font-medium rounded-full border ${styles[status]}`}
    >
      {STATUS_LABELS[status]}
    </span>
  );
}

export function DocumentosPage() {
  const { accessToken } = useAuth();
  const [documents, setDocuments] = useState<IndexedDocument[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [dragOver, setDragOver] = useState(false);
  const [filterStatus, setFilterStatus] = useState<DocStatus | "">("");
  const [filterType, setFilterType] = useState<DocType | "">("");
  const [searchName, setSearchName] = useState("");
  const [deleteModal, setDeleteModal] = useState<IndexedDocument | null>(null);
  const [reindexingId, setReindexingId] = useState<number | null>(null);
  const [deletingId, setDeletingId] = useState<number | null>(null);
  const [chunksModalDoc, setChunksModalDoc] = useState<IndexedDocument | null>(null);
  const [chunks, setChunks] = useState<DocumentChunk[]>([]);
  const [chunksLoading, setChunksLoading] = useState(false);
  const [chunksError, setChunksError] = useState<string | null>(null);
  // Opciones de fragmentación al subir
  const [chunkStrategy, setChunkStrategy] = useState<ChunkStrategy>("characters");
  const [chunkSize, setChunkSize] = useState<string>("1000");
  const [chunkOverlap, setChunkOverlap] = useState<string>("200");

  const fetchList = useCallback(async () => {
    if (!accessToken) return;
    setLoading(true);
    setError(null);
    try {
      const list = await listDocuments(accessToken);
      setDocuments(list);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Error al cargar documentos");
    } finally {
      setLoading(false);
    }
  }, [accessToken]);

  useEffect(() => {
    fetchList();
  }, [fetchList]);

  const filtered = documents.filter((d) => {
    if (filterStatus && d.status !== filterStatus) return false;
    if (filterType && d.doc_type !== filterType) return false;
    if (
      searchName &&
      !d.name.toLowerCase().includes(searchName.toLowerCase())
    )
      return false;
    return true;
  });

  async function handleUpload(files: FileList | null) {
    if (!files?.length || !accessToken) return;
    setUploadError(null);
    setUploading(true);
    try {
      const file = files[0];
      const ext = (file.name || "").split(".").pop()?.toLowerCase();
      const typeMap: Record<string, DocType> = {
        pdf: "pdf",
        docx: "docx",
        doc: "docx",
        txt: "txt",
        csv: "csv",
      };
      const docType = typeMap[ext || ""] || "txt";
      const chunkOptions: ChunkOptions = {
        chunk_strategy: chunkStrategy,
      };
      if (chunkStrategy === "characters") {
        const size = parseInt(chunkSize, 10);
        const overlap = parseInt(chunkOverlap, 10);
        if (!Number.isNaN(size) && size >= 100) chunkOptions.chunk_size = size;
        if (!Number.isNaN(overlap) && overlap >= 0) chunkOptions.chunk_overlap = overlap;
      }
      await uploadDocument(accessToken, file, undefined, docType, chunkOptions);
      await fetchList();
    } catch (e) {
      setUploadError(e instanceof Error ? e.message : "Error al subir");
    } finally {
      setUploading(false);
    }
  }

  async function handleReindex(doc: IndexedDocument) {
    if (!accessToken) return;
    setReindexingId(doc.id);
    setError(null);
    try {
      const updated = await reindexDocument(accessToken, doc.id);
      setDocuments((prev) =>
        prev.map((d) => (d.id === updated.id ? updated : d))
      );
    } catch (e) {
      setError(e instanceof Error ? e.message : "Error al reindexar");
    } finally {
      setReindexingId(null);
    }
  }

  async function handleDeleteConfirm(doc: IndexedDocument) {
    if (!accessToken) return;
    setDeletingId(doc.id);
    setError(null);
    try {
      await deleteDocument(accessToken, doc.id);
      setDocuments((prev) => prev.filter((d) => d.id !== doc.id));
      setDeleteModal(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Error al eliminar");
    } finally {
      setDeletingId(null);
    }
  }

  async function handleOpenChunksModal(doc: IndexedDocument) {
    if (!accessToken) return;
    setChunksModalDoc(doc);
    setChunksError(null);
    setChunks([]);
    setChunksLoading(true);
    try {
      const res = await getDocumentChunks(accessToken, doc.id);
      setChunks(res.chunks);
    } catch (e) {
      setChunksError(e instanceof Error ? e.message : "Error al cargar fragmentos");
    } finally {
      setChunksLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-xl font-bold text-slate-800">Documentos (base de conocimiento)</h1>
      <p className="text-slate-500 text-sm">
        Sube documentos para que el agente pueda consultarlos. Formatos: PDF, Word, TXT, CSV.
      </p>

      {/* Opciones de fragmentación */}
      <div className="bg-white rounded-xl border border-slate-200 p-4">
        <h2 className="text-sm font-semibold text-slate-700 mb-3">Fragmentación al indexar</h2>
        <div className="flex flex-wrap gap-4 items-end">
          <div>
            <label htmlFor="chunk-strategy" className="block text-xs text-slate-500 mb-1">
              Estrategia
            </label>
            <select
              id="chunk-strategy"
              value={chunkStrategy}
              onChange={(e) => setChunkStrategy(e.target.value as ChunkStrategy)}
              className="px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-sky-500 min-w-[220px]"
            >
              <option value="characters">Por caracteres (tamaño y solapamiento)</option>
              <option value="markdown_sections">Por secciones (encabezados Markdown # ## ###)</option>
            </select>
          </div>
          {chunkStrategy === "characters" && (
            <>
              <div>
                <label htmlFor="chunk-size" className="block text-xs text-slate-500 mb-1">
                  Caracteres por fragmento
                </label>
                <input
                  id="chunk-size"
                  type="number"
                  min={100}
                  max={10000}
                  value={chunkSize}
                  onChange={(e) => setChunkSize(e.target.value)}
                  className="px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-sky-500 w-32"
                />
              </div>
              <div>
                <label htmlFor="chunk-overlap" className="block text-xs text-slate-500 mb-1">
                  Solapamiento (caracteres)
                </label>
                <input
                  id="chunk-overlap"
                  type="number"
                  min={0}
                  max={2000}
                  value={chunkOverlap}
                  onChange={(e) => setChunkOverlap(e.target.value)}
                  className="px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-sky-500 w-32"
                />
              </div>
            </>
          )}
        </div>
        <p className="text-xs text-slate-400 mt-2">
          {chunkStrategy === "characters"
            ? "Se divide el texto en bloques del tamaño indicado, con solapamiento entre fragmentos."
            : "Cada fragmento es una sección delimitada por encabezados Markdown (# ## ###). Útil para .md o .txt con estructura."}
        </p>
      </div>

      {/* Subir */}
      <div
        onDragOver={(e) => {
          e.preventDefault();
          setDragOver(true);
        }}
        onDragLeave={() => setDragOver(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragOver(false);
          handleUpload(e.dataTransfer.files);
        }}
        className={`border-2 border-dashed rounded-xl p-8 text-center transition-colors ${
          dragOver ? "border-sky-400 bg-sky-50" : "border-slate-200 bg-slate-50"
        } ${uploading ? "opacity-60 pointer-events-none" : ""}`}
      >
        <input
          type="file"
          accept={ACCEPT}
          className="hidden"
          id="doc-upload"
          multiple={false}
          onChange={(e) => handleUpload(e.target.files)}
          disabled={uploading}
        />
        <label htmlFor="doc-upload" className="cursor-pointer block">
          <span className="text-slate-600 font-medium">
            {uploading ? "Subiendo e indexando…" : "Arrastra un archivo aquí o haz clic para elegir"}
          </span>
          <p className="text-slate-400 text-sm mt-1">PDF, Word (.docx), texto plano, CSV</p>
        </label>
        {uploadError && (
          <p className="mt-2 text-sm text-red-600" role="alert">
            {uploadError}
          </p>
        )}
      </div>

      {/* Filtros y búsqueda */}
      <div className="flex flex-wrap gap-3 items-center">
        <input
          type="text"
          placeholder="Buscar por nombre"
          value={searchName}
          onChange={(e) => setSearchName(e.target.value)}
          className="px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-sky-500 w-48"
        />
        <select
          value={filterStatus}
          onChange={(e) => setFilterStatus((e.target.value || "") as DocStatus | "")}
          className="px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-sky-500"
        >
          <option value="">Todos los estados</option>
          {(Object.keys(STATUS_LABELS) as DocStatus[]).map((s) => (
            <option key={s} value={s}>
              {STATUS_LABELS[s]}
            </option>
          ))}
        </select>
        <select
          value={filterType}
          onChange={(e) => setFilterType((e.target.value || "") as DocType | "")}
          className="px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-sky-500"
        >
          <option value="">Todos los tipos</option>
          {ALLOWED_TYPES.map((t) => (
            <option key={t} value={t}>
              {DOC_TYPE_LABELS[t]}
            </option>
          ))}
        </select>
      </div>

      {error && (
        <p className="text-sm text-red-600 bg-red-50 px-3 py-2 rounded-lg" role="alert">
          {error}
        </p>
      )}

      {loading ? (
        <p className="text-slate-500">Cargando documentos…</p>
      ) : filtered.length === 0 ? (
        <div className="bg-white rounded-xl border border-slate-200 p-8 text-center text-slate-500">
          {documents.length === 0
            ? "Aún no hay documentos. Sube el primero arriba."
            : "No hay documentos que coincidan con los filtros."}
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full border border-slate-200 rounded-xl overflow-hidden bg-white">
            <thead className="bg-slate-100 border-b border-slate-200">
              <tr>
                <th className="text-left px-4 py-3 text-slate-800 font-medium">Nombre</th>
                <th className="text-left px-4 py-3 text-slate-800 font-medium">Tipo</th>
                <th className="text-left px-4 py-3 text-slate-800 font-medium">Fecha</th>
                <th className="text-left px-4 py-3 text-slate-800 font-medium">Estado</th>
                <th className="text-left px-4 py-3 text-slate-800 font-medium">Fragmentos</th>
                <th className="text-left px-4 py-3 text-slate-800 font-medium">Fragmentación</th>
                <th className="text-left px-4 py-3 text-slate-800 font-medium">Acciones</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((d) => (
                <tr
                  key={d.id}
                  className="border-b border-slate-100 hover:bg-slate-50 transition-colors"
                >
                  <td className="px-4 py-3">
                    <button
                      type="button"
                      onClick={() => handleOpenChunksModal(d)}
                      className="text-sky-600 hover:text-sky-800 hover:underline font-medium text-left"
                    >
                      {d.name}
                    </button>
                  </td>
                  <td className="px-4 py-3 text-slate-600">
                    {DOC_TYPE_LABELS[d.doc_type]}
                  </td>
                  <td className="px-4 py-3 text-slate-600 text-sm">
                    {formatDate(d.uploaded_at)}
                  </td>
                  <td className="px-4 py-3">
                    <StatusBadge status={d.status} />
                    {d.status === "error" && d.error_message && (
                      <p className="text-xs text-red-600 mt-1 max-w-xs truncate" title={d.error_message}>
                        {d.error_message}
                      </p>
                    )}
                  </td>
                  <td className="px-4 py-3 text-slate-600">{d.chunk_count}</td>
                  <td className="px-4 py-3 text-slate-600 text-sm">
                    {d.chunk_strategy === "markdown_sections"
                      ? "Por secciones"
                      : `Caracteres${d.chunk_size != null ? ` (${d.chunk_size}` : ""}${d.chunk_overlap != null ? `, +${d.chunk_overlap}` : ""}${d.chunk_size != null ? ")" : ""}`}
                  </td>
                  <td className="px-4 py-3 flex gap-2">
                    <button
                      type="button"
                      onClick={() => handleReindex(d)}
                      disabled={reindexingId === d.id}
                      className="text-sm text-sky-600 hover:text-sky-700 font-medium disabled:opacity-50"
                    >
                      {reindexingId === d.id ? "Reindexando…" : "Reindexar"}
                    </button>
                    <button
                      type="button"
                      onClick={() => setDeleteModal(d)}
                      className="text-sm text-red-600 hover:text-red-700 font-medium"
                    >
                      Eliminar
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Modal fragmentos */}
      {chunksModalDoc && (
        <div
          className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4"
          role="dialog"
          aria-modal="true"
          aria-labelledby="chunks-modal-title"
        >
          <div className="bg-white rounded-xl shadow-2xl w-full max-w-4xl max-h-[85vh] flex flex-col">
            <div className="p-4 border-b border-slate-200 flex items-center justify-between shrink-0">
              <h2 id="chunks-modal-title" className="text-lg font-bold text-slate-800">
                Fragmentos: {chunksModalDoc.name}
              </h2>
              <button
                type="button"
                onClick={() => setChunksModalDoc(null)}
                className="p-2 rounded-lg hover:bg-slate-100 text-slate-600"
                aria-label="Cerrar"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
            <div className="p-4 overflow-y-auto flex-1 min-h-0">
              {chunksLoading ? (
                <p className="text-slate-500">Cargando fragmentos…</p>
              ) : chunksError ? (
                <p className="text-red-600" role="alert">{chunksError}</p>
              ) : chunks.length === 0 ? (
                <p className="text-slate-500">No hay fragmentos indexados para este documento.</p>
              ) : (
                <ul className="space-y-4">
                  {chunks.map((c) => (
                    <li
                      key={c.chunk_id}
                      className="border border-sky-200 rounded-lg p-4 bg-sky-50/90"
                    >
                      <div className="flex items-center gap-2 mb-2 text-sm text-slate-600">
                        <span className="font-semibold text-slate-700">Fragmento {c.index}</span>
                        {c.page != null && <span>· Página {c.page}</span>}
                        {c.section && <span>· {c.section}</span>}
                      </div>
                      <MarkdownContent content={c.content} className="text-sm break-words" />
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Modal eliminar */}
      {deleteModal && (
        <div
          className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4"
          role="dialog"
          aria-modal="true"
          aria-labelledby="delete-modal-title"
        >
          <div className="bg-white rounded-xl shadow-2xl max-w-md w-full p-6">
            <h2 id="delete-modal-title" className="text-lg font-bold text-slate-800 mb-2">
              Eliminar documento
            </h2>
            <p className="text-slate-600 mb-4">
              ¿Eliminar &quot;{deleteModal.name}&quot;? Se quitará del índice y ya no se usará en las búsquedas.
            </p>
            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setDeleteModal(null)}
                className="px-4 py-2 rounded-lg border border-slate-200 text-slate-600 hover:bg-slate-50"
              >
                Cancelar
              </button>
              <button
                type="button"
                onClick={() => handleDeleteConfirm(deleteModal)}
                disabled={deletingId === deleteModal.id}
                className="px-4 py-2 rounded-lg bg-red-600 text-white hover:bg-red-700 disabled:opacity-50"
              >
                {deletingId === deleteModal.id ? "Eliminando…" : "Eliminar"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
