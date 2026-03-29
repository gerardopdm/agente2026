/**
 * Botón (ícono de herramientas) que abre un modal con las herramientas utilizadas
 * y los parámetros enviados. Solo visible para usuario admin.
 */

import { useState } from "react";

export interface ToolCallFromApi {
  name: string;
  args: Record<string, unknown>;
}

interface ToolsInfoButtonProps {
  /** Lista de invocaciones (nombre + argumentos) devueltas por el agente. */
  toolCalls: ToolCallFromApi[];
  className?: string;
}

/** Ícono pequeño de herramientas (engranaje). */
function ToolsIcon({ className = "w-4 h-4" }: { className?: string }) {
  return (
    <svg
      className={className}
      fill="none"
      stroke="currentColor"
      viewBox="0 0 24 24"
      aria-hidden
    >
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth={2}
        d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"
      />
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth={2}
        d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"
      />
    </svg>
  );
}

function formatArgs(args: Record<string, unknown>): string {
  if (Object.keys(args).length === 0) return "—";
  try {
    return JSON.stringify(args, null, 2);
  } catch {
    return String(args);
  }
}

export function ToolsInfoButton({
  toolCalls = [],
  className = "",
}: ToolsInfoButtonProps) {
  const [open, setOpen] = useState(false);

  if (toolCalls.length === 0) return null;

  return (
    <>
      <button
        type="button"
        onClick={(e) => {
          e.stopPropagation();
          setOpen(true);
        }}
        className={`inline-flex items-center justify-center p-1.5 rounded-full border border-slate-300 bg-slate-100/80 text-slate-500 hover:bg-slate-200 hover:text-slate-700 focus:outline-none focus:ring-2 focus:ring-sky-400 focus:ring-offset-1 transition-colors ${className}`}
        aria-label="Ver herramientas utilizadas"
        title="Herramientas utilizadas"
      >
        <ToolsIcon />
      </button>

      {open && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/40"
          role="dialog"
          aria-modal="true"
          aria-labelledby="tools-info-dialog-title"
          onClick={() => setOpen(false)}
        >
          <div
            className="bg-white rounded-xl shadow-lg border border-slate-200 w-full max-w-lg max-h-[80vh] flex flex-col"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between p-4 border-b border-slate-200">
              <h2 id="tools-info-dialog-title" className="text-base font-semibold text-slate-800">
                Herramientas utilizadas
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
            <div className="p-4 overflow-y-auto">
              <ul className="space-y-4">
                {toolCalls.map((tc, i) => (
                  <li
                    key={i}
                    className="text-sm bg-slate-50 rounded-lg border border-slate-200 overflow-hidden"
                  >
                    <div className="px-3 py-2 border-b border-slate-200 bg-slate-100/80 font-medium text-slate-800">
                      {tc.name}
                    </div>
                    <pre className="px-3 py-2 text-slate-600 whitespace-pre-wrap break-all font-mono text-xs">
                      {formatArgs(tc.args)}
                    </pre>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
