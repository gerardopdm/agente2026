/**
 * Bloque "Fuentes utilizadas" para mensajes del agente con citas RAG.
 * Fase 5 — PRD_ui: documento, sección/página; diseño tipo card o lista compacta.
 */

export interface Source {
  source: string;
  page?: number | null;
  section?: string | null;
  content?: string;
  /** Similitud (0–1) si está disponible. */
  score?: number | null;
}

interface SourcesBlockProps {
  sources: Source[];
  className?: string;
}

export function SourcesBlock({ sources, className = "" }: SourcesBlockProps) {
  if (!sources.length) return null;

  return (
    <div
      className={`mt-3 pt-3 border-t border-slate-200 ${className}`}
      role="region"
      aria-label="Fuentes utilizadas"
    >
      <p className="text-xs font-semibold text-slate-600 mb-2">Fuentes utilizadas</p>
      <ul className="space-y-1.5">
        {sources.map((s, i) => (
          <li
            key={i}
            className="text-xs text-slate-600 bg-slate-50 rounded-lg px-3 py-2 border border-slate-200"
          >
            <span className="font-medium text-slate-700">{s.source}</span>
            {(s.page != null || s.section) && (
              <span className="text-slate-500 ml-1">
                {[s.section, s.page != null ? `p. ${s.page}` : null]
                  .filter(Boolean)
                  .join(" — ")}
              </span>
            )}
            {s.content && (
              <p className="mt-1 text-slate-500 line-clamp-2">{s.content}</p>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}
