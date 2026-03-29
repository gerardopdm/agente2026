/**
 * Botón discreto (ⓘ) que al pulsar abre un modal con la fuente de la respuesta:
 * tipo (RAG, API, LLM) y lista de documentos consultados.
 * Al hacer clic en un documento se abre un modal adicional con los fragmentos de ese documento.
 */

import { useState, useMemo } from "react";
import type { Source } from "./SourcesBlock";

interface SourceInfoButtonProps {
  /** Si hay citas RAG (documentos). */
  hasRagSources: boolean;
  /** Herramientas registradas por el backend para esta respuesta. */
  toolsUsed?: string[];
  /** Invocaciones concretas a herramientas; sirve de respaldo si toolsUsed no vino poblado. */
  toolCalls?: Array<{ name: string }>;
  /** Lista de fuentes RAG (cada una puede ser un fragmento con content). */
  sources?: Source[];
  /** Nombre del modelo LLM usado para esta respuesta (ej. gpt-4o-mini). */
  llmModel?: string;
  /** Proveedor del modelo (etiqueta legible, ej. OpenAI). */
  llmProviderLabel?: string;
  className?: string;
}

function getSourceLabels(
  hasRagSources: boolean,
  toolsUsed: string[],
  toolCalls: Array<{ name: string }>
): string[] {
  const labels: string[] = [];
  const hasAnyTools = toolsUsed.length > 0 || toolCalls.length > 0;
  const usedApi = toolsUsed.includes("query_rest_api");
  const usedMcp = toolsUsed.includes("query_mcp_tool");

  if (hasRagSources) labels.push("RAG (documentos indexados)");
  if (usedApi) labels.push("API externa");
  if (usedMcp) labels.push("Herramienta MCP");
  if (hasAnyTools && !usedApi && !usedMcp) labels.push("Herramientas del agente");
  if (!hasRagSources && !hasAnyTools) labels.push("Conocimiento del modelo (LLM)");
  return labels;
}

/** Extrae solo el nombre del archivo de una ruta (sin directorios). */
function getFileName(pathOrUrl: string): string {
  const normalized = pathOrUrl.replace(/\\/g, "/");
  const lastSlash = normalized.lastIndexOf("/");
  return lastSlash >= 0 ? normalized.slice(lastSlash + 1) : pathOrUrl;
}

/** Formatea el score como porcentaje de similitud (score en 0–1). */
function formatSimilarity(score: number | null | undefined): string {
  if (score == null) return "—";
  const pct = Math.round(Math.max(0, Math.min(1, score)) * 100);
  return `${pct} %`;
}

/** Agrupa fuentes por documento (source). */
function groupSourcesByDocument(sources: Source[]): Map<string, Source[]> {
  const byDoc = new Map<string, Source[]>();
  for (const s of sources) {
    const key = s.source;
    if (!byDoc.has(key)) byDoc.set(key, []);
    byDoc.get(key)!.push(s);
  }
  return byDoc;
}

function formatLlmSummary(model?: string, providerLabel?: string): string | null {
  const m = model?.trim();
  const p = providerLabel?.trim();
  if (p && m) return `${p} · ${m}`;
  if (m) return m;
  if (p) return p;
  return null;
}

export function SourceInfoButton({
  hasRagSources,
  toolsUsed = [],
  toolCalls = [],
  sources = [],
  llmModel,
  llmProviderLabel,
  className = "",
}: SourceInfoButtonProps) {
  const [open, setOpen] = useState(false);
  const [documentForFragments, setDocumentForFragments] = useState<{ name: string; fragments: Source[] } | null>(null);
  const labels = getSourceLabels(hasRagSources, toolsUsed, toolCalls);

  const sourcesByDocument = useMemo(() => groupSourcesByDocument(sources), [sources]);
  const llmSummary = formatLlmSummary(llmModel, llmProviderLabel);
  const buttonAriaLabel = llmSummary
    ? `Ver fuentes consultadas y modelo: ${llmSummary}`
    : "Ver fuentes consultadas";
  const buttonTitle = llmSummary ? `Fuentes consultadas — ${llmSummary}` : "Fuentes consultadas";

  const handleCloseFragmentsModal = () => setDocumentForFragments(null);
  const handleCloseSourcesModal = () => {
    setOpen(false);
    setDocumentForFragments(null);
  };

  return (
    <>
      <button
        type="button"
        onClick={(e) => {
          e.stopPropagation();
          setOpen(true);
        }}
        className={`inline-flex flex-col items-center justify-center gap-0.5 px-2 py-1 rounded-full border border-slate-300 bg-slate-100/80 text-slate-500 hover:bg-slate-200 hover:text-slate-700 focus:outline-none focus:ring-2 focus:ring-sky-400 focus:ring-offset-1 transition-colors max-w-[14rem] ${className}`}
        aria-label={buttonAriaLabel}
        title={buttonTitle}
      >
        <span className="text-xs font-medium leading-tight text-center">Fuentes consultadas</span>
        {llmSummary && (
          <span className="text-[10px] font-normal leading-tight text-slate-500 text-center line-clamp-2 break-all">
            {llmSummary}
          </span>
        )}
      </button>

      {open && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/40"
          role="dialog"
          aria-modal="true"
          aria-labelledby="source-info-dialog-title"
          onClick={handleCloseSourcesModal}
        >
          <div
            className="bg-white rounded-xl shadow-lg border border-slate-200 w-full max-w-sm max-h-[80vh] flex flex-col"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between p-4 border-b border-slate-200">
              <h2 id="source-info-dialog-title" className="text-base font-semibold text-slate-800">
                Fuentes consultadas
              </h2>
              <button
                type="button"
                onClick={handleCloseSourcesModal}
                className="p-1.5 rounded-lg text-slate-400 hover:text-slate-600 hover:bg-slate-100"
                aria-label="Cerrar"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
            <div className="p-4 overflow-y-auto">
              {llmSummary && (
                <>
                  <p className="text-sm font-medium text-slate-700 mb-1">Modelo de lenguaje</p>
                  <p className="text-sm text-slate-600 mb-4 break-words">{llmSummary}</p>
                </>
              )}
              <p className="text-sm font-medium text-slate-700 mb-2">Tipo de fuente</p>
              <ul className="space-y-1 mb-4">
                {labels.map((label, i) => (
                  <li key={i} className="text-sm text-slate-600">
                    {label}
                  </li>
                ))}
              </ul>
              {sourcesByDocument.size > 0 && (
                <>
                  <p className="text-sm font-medium text-slate-700 mb-2">Documentos consultados (clic para ver fragmentos)</p>
                  <ul className="space-y-1.5">
                    {Array.from(sourcesByDocument.entries()).map(([docSource, frags]) => (
                      <li key={docSource}>
                        <button
                          type="button"
                          onClick={(e) => {
                            e.stopPropagation();
                            setDocumentForFragments({
                              name: getFileName(docSource) || docSource,
                              fragments: frags,
                            });
                          }}
                          className="w-full text-left text-sm text-slate-600 bg-slate-50 rounded-lg px-3 py-2 border border-slate-200 flex justify-between items-center gap-2 hover:bg-slate-100 hover:border-slate-300 transition-colors"
                        >
                          <span className="truncate min-w-0">{getFileName(docSource) || docSource}</span>
                          <span className="flex-shrink-0 font-medium text-slate-700">
                            {frags.length} {frags.length === 1 ? "fragmento" : "fragmentos"}
                          </span>
                        </button>
                      </li>
                    ))}
                  </ul>
                </>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Modal de fragmentos del documento seleccionado */}
      {documentForFragments && (
        <div
          className="fixed inset-0 z-[60] flex items-center justify-center p-4 bg-black/40"
          role="dialog"
          aria-modal="true"
          aria-labelledby="fragments-dialog-title"
          onClick={handleCloseFragmentsModal}
        >
          <div
            className="bg-white rounded-xl shadow-lg border border-slate-200 w-full max-w-2xl max-h-[85vh] flex flex-col"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between p-4 border-b border-slate-200">
              <h2 id="fragments-dialog-title" className="text-base font-semibold text-slate-800">
                Fragmentos: {documentForFragments.name}
              </h2>
              <button
                type="button"
                onClick={handleCloseFragmentsModal}
                className="p-1.5 rounded-lg text-slate-400 hover:text-slate-600 hover:bg-slate-100"
                aria-label="Cerrar"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
            <div className="p-4 overflow-y-auto space-y-4">
              {documentForFragments.fragments.map((frag, i) => (
                <div
                  key={i}
                  className="text-sm bg-slate-50 rounded-lg px-4 py-3 border border-slate-200"
                >
                  <div className="flex flex-wrap items-center gap-3 mb-2 text-slate-500">
                    <span className="font-medium text-slate-600">
                      Similitud: {formatSimilarity(frag.score)}
                    </span>
                    {(frag.section != null && frag.section !== "") && (
                      <span>Sección: {frag.section}</span>
                    )}
                    {frag.page != null && (
                      <span>p. {frag.page}</span>
                    )}
                  </div>
                  <p className="text-slate-700 whitespace-pre-wrap">{frag.content || "—"}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </>
  );
}
