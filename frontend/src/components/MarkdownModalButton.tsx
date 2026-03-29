/**
 * Botón "markdown" que abre un modal con la respuesta cruda del LLM
 * (antes del renderizado con ReactMarkdown).
 */

import { useState } from "react";

interface MarkdownModalButtonProps {
  /** Contenido crudo (markdown) recibido del LLM. */
  content: string;
  className?: string;
}

export function MarkdownModalButton({ content, className = "" }: MarkdownModalButtonProps) {
  const [open, setOpen] = useState(false);

  return (
    <>
      <button
        type="button"
        onClick={(e) => {
          e.stopPropagation();
          setOpen(true);
        }}
        className={`inline-flex items-center justify-center px-2 py-1 rounded-full border border-slate-300 bg-slate-100/80 text-slate-500 hover:bg-slate-200 hover:text-slate-700 focus:outline-none focus:ring-2 focus:ring-sky-400 focus:ring-offset-1 transition-colors ${className}`}
        aria-label="Ver markdown original"
        title="Markdown"
      >
        <span className="text-xs font-medium leading-none">Markdown</span>
      </button>

      {open && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/40"
          role="dialog"
          aria-modal="true"
          aria-labelledby="markdown-dialog-title"
          onClick={() => setOpen(false)}
        >
          <div
            className="bg-white rounded-xl shadow-lg border border-slate-200 w-full max-w-2xl max-h-[85vh] flex flex-col"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between p-4 border-b border-slate-200">
              <h2 id="markdown-dialog-title" className="text-base font-semibold text-slate-800">
                Respuesta en Markdown (texto original del LLM)
              </h2>
              <button
                type="button"
                onClick={() => setOpen(false)}
                className="p-1.5 rounded-lg text-slate-400 hover:text-slate-600 hover:bg-slate-100"
                aria-label="Cerrar"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
            <div className="p-4 overflow-y-auto flex-1 min-h-0">
              <pre className="text-sm text-slate-700 bg-slate-50 rounded-lg p-4 border border-slate-200 whitespace-pre-wrap font-mono break-words">
                <code>{content || "(sin contenido)"}</code>
              </pre>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
