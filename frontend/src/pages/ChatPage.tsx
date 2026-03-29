import { useRef, useEffect, useState, type FormEvent } from "react";
import { useAuth } from "../auth/AuthContext";
import {
  listConversations,
  createConversation,
  getConversation,
  sendMessage,
  deleteConversation,
  updateConversation,
  getSystemPrompt,
  type ConversationListItem,
  type SourceFromApi,
} from "../api/conversations";
import { MarkdownContent } from "../components/MarkdownContent";
import { MarkdownModalButton } from "../components/MarkdownModalButton";
import { SourceInfoButton } from "../components/SourceInfoButton";
import { ToolsInfoButton } from "../components/ToolsInfoButton";
import type { Source } from "../components/SourcesBlock";
import type { ToolCallFromApi } from "../api/conversations";

interface Message {
  role: "user" | "assistant";
  content: string;
  sources?: Source[];
  tools_used?: string[];
  tool_calls?: ToolCallFromApi[];
  llm_model?: string;
  llm_provider_label?: string;
}

function mapSources(sources: SourceFromApi[] | undefined): Source[] {
  if (!sources?.length) return [];
  return sources.map((s) => ({
    source: s.source,
    section: s.section ?? null,
    page: s.page ?? null,
    content: s.content,
    score: s.score ?? null,
  }));
}

function formatConversationDate(iso: string): string {
  const d = new Date(iso);
  const today = new Date();
  if (d.toDateString() === today.toDateString()) return "Hoy";
  const yesterday = new Date(today);
  yesterday.setDate(yesterday.getDate() - 1);
  if (d.toDateString() === yesterday.toDateString()) return "Ayer";
  return d.toLocaleDateString("es", { day: "numeric", month: "short" });
}

export function ChatPage() {
  const { accessToken, user } = useAuth();
  const [conversations, setConversations] = useState<ConversationListItem[]>([]);
  const [showSystemPromptModal, setShowSystemPromptModal] = useState(false);
  const [systemPromptText, setSystemPromptText] = useState<string | null>(null);
  const [loadingSystemPrompt, setLoadingSystemPrompt] = useState(false);
  const [currentId, setCurrentId] = useState<number | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [loadingList, setLoadingList] = useState(true);
  const [loadingDetail, setLoadingDetail] = useState(false);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [input, setInput] = useState("");
  const [conversationToDelete, setConversationToDelete] = useState<{ id: number; title: string } | null>(null);
  const [deleting, setDeleting] = useState(false);
  const [showNewConversationModal, setShowNewConversationModal] = useState(false);
  const [newConversationTitle, setNewConversationTitle] = useState("");
  const [conversationToRename, setConversationToRename] = useState<{ id: number; title: string } | null>(null);
  const [renameTitle, setRenameTitle] = useState("");
  const [renaming, setRenaming] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const [copiedId, setCopiedId] = useState<number | null>(null);

  const handleCopy = async (content: string, index: number) => {
    try {
      await navigator.clipboard.writeText(content);
      setCopiedId(index);
      setTimeout(() => setCopiedId(null), 2000);
    } catch {
      setError("No se pudo copiar");
    }
  };

  const fetchList = async () => {
    if (!accessToken) return;
    setLoadingList(true);
    setError(null);
    try {
      const list = await listConversations(accessToken);
      setConversations(list);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Error al cargar conversaciones");
    } finally {
      setLoadingList(false);
    }
  };

  useEffect(() => {
    fetchList();
  }, [accessToken]);

  const loadConversation = async (id: number) => {
    if (!accessToken) return;
    setLoadingDetail(true);
    setError(null);
    setCurrentId(id);
    try {
      const detail = await getConversation(accessToken, id);
      setMessages(
        detail.messages
          .filter((m) => m.role === "user" || m.role === "assistant")
          .map((m) => ({
            role: m.role as "user" | "assistant",
            content: m.content,
            sources: m.metadata?.sources ? mapSources(m.metadata.sources) : undefined,
            tools_used: m.metadata?.tools_used,
            tool_calls: m.metadata?.tool_calls,
            llm_model: m.metadata?.llm_model,
            llm_provider_label: m.metadata?.llm_provider_label,
          }))
      );
    } catch (e) {
      setError(e instanceof Error ? e.message : "Error al cargar la conversación");
      setMessages([]);
    } finally {
      setLoadingDetail(false);
    }
  };

  const openNewConversationModal = () => {
    setNewConversationTitle("");
    setShowNewConversationModal(true);
  };

  const handleCreateConversationWithTitle = async () => {
    if (!accessToken) return;
    const title = newConversationTitle.trim() || undefined;
    setError(null);
    setSending(true);
    setShowNewConversationModal(false);
    setNewConversationTitle("");
    try {
      const created = await createConversation(accessToken, title);
      setCurrentId(created.id);
      setMessages([]);
      await fetchList();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Error al crear conversación");
    } finally {
      setSending(false);
    }
  };

  const handleSelectConversation = (id: number) => {
    if (id === currentId) return;
    loadConversation(id);
  };

  const openRenameModal = (c: ConversationListItem) => {
    setConversationToRename({ id: c.id, title: c.title || "" });
    setRenameTitle(c.title || "");
  };

  const handleConfirmRename = async () => {
    if (!accessToken || !conversationToRename) return;
    const title = renameTitle.trim() || "Sin título";
    setRenaming(true);
    setError(null);
    try {
      await updateConversation(accessToken, conversationToRename.id, title);
      setConversationToRename(null);
      setRenameTitle("");
      await fetchList();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Error al renombrar");
    } finally {
      setRenaming(false);
    }
  };

  const handleConfirmDelete = async () => {
    if (!accessToken || !conversationToDelete) return;
    setDeleting(true);
    setError(null);
    try {
      await deleteConversation(accessToken, conversationToDelete.id);
      if (currentId === conversationToDelete.id) {
        setCurrentId(null);
        setMessages([]);
      }
      setConversationToDelete(null);
      await fetchList();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Error al eliminar");
    } finally {
      setDeleting(false);
    }
  };

  const openSystemPromptModal = () => {
    setShowSystemPromptModal(true);
    setSystemPromptText(null);
    if (!accessToken) return;
    setLoadingSystemPrompt(true);
    getSystemPrompt(accessToken)
      .then((data) => setSystemPromptText(data.system_prompt))
      .catch(() => setSystemPromptText(""))
      .finally(() => setLoadingSystemPrompt(false));
  };

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    const text = input.trim();
    if (!text || !accessToken) return;

    let convId = currentId;
    if (convId == null) {
      setSending(true);
      try {
        const created = await createConversation(accessToken);
        convId = created.id;
        setCurrentId(convId);
        setMessages([]);
        await fetchList();
      } catch (err) {
        setError(err instanceof Error ? err.message : "Error al crear conversación");
        setSending(false);
        return;
      }
      setSending(false);
    }

    setError(null);
    setInput("");
    setMessages((prev) => [...prev, { role: "user", content: text }]);
    setSending(true);

    try {
      const resp = await sendMessage(accessToken, convId, text);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: resp.content,
          sources: mapSources(resp.sources),
          tools_used: resp.tools_used,
          tool_calls: resp.tool_calls,
          llm_model: resp.llm_model ?? resp.message?.metadata?.llm_model,
          llm_provider_label:
            resp.llm_provider_label ?? resp.message?.metadata?.llm_provider_label,
        },
      ]);
      await fetchList();
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Error al obtener respuesta";
      setError(msg);
      setMessages((prev) => [...prev, { role: "assistant", content: `Error: ${msg}` }]);
    } finally {
      setSending(false);
      setTimeout(() => inputRef.current?.focus(), 0);
    }
  }

  return (
    <>
      {/* Modal: título para nueva conversación */}
      {showNewConversationModal && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/40"
          role="dialog"
          aria-modal="true"
          aria-labelledby="new-conversation-dialog-title"
          onClick={() => setShowNewConversationModal(false)}
        >
          <div
            className="bg-white rounded-xl shadow-lg border border-slate-200 w-full max-w-sm p-5"
            onClick={(e) => e.stopPropagation()}
          >
            <h2 id="new-conversation-dialog-title" className="text-base font-semibold text-slate-800 mb-3">
              Nueva conversación
            </h2>
            <label htmlFor="new-conversation-title" className="block text-sm font-medium text-slate-700 mb-1.5">
              Título de la conversación
            </label>
            <input
              id="new-conversation-title"
              type="text"
              value={newConversationTitle}
              onChange={(e) => setNewConversationTitle(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") {
                  e.preventDefault();
                  handleCreateConversationWithTitle();
                }
                if (e.key === "Escape") setShowNewConversationModal(false);
              }}
              placeholder="Ej. Resumen del proyecto"
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-sky-500 focus:border-transparent"
              autoFocus
            />
            <div className="flex justify-end gap-2 mt-4">
              <button
                type="button"
                onClick={() => setShowNewConversationModal(false)}
                className="px-3 py-1.5 rounded-lg border border-slate-300 text-slate-700 text-sm font-medium hover:bg-slate-50"
              >
                Cancelar
              </button>
              <button
                type="button"
                onClick={handleCreateConversationWithTitle}
                disabled={sending}
                className="px-3 py-1.5 rounded-lg bg-sky-600 text-white text-sm font-medium hover:bg-sky-700 disabled:opacity-50"
              >
                {sending ? "Creando…" : "Crear"}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Modal renombrar conversación */}
      {conversationToRename && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/40"
          role="dialog"
          aria-modal="true"
          aria-labelledby="rename-dialog-title"
          onClick={() => !renaming && (setConversationToRename(null), setRenameTitle(""))}
        >
          <div
            className="bg-white rounded-xl shadow-lg border border-slate-200 w-full max-w-sm p-5"
            onClick={(e) => e.stopPropagation()}
          >
            <h2 id="rename-dialog-title" className="text-base font-semibold text-slate-800 mb-3">
              Renombrar conversación
            </h2>
            <label htmlFor="rename-conversation-title" className="block text-sm font-medium text-slate-700 mb-1.5">
              Título
            </label>
            <input
              id="rename-conversation-title"
              type="text"
              value={renameTitle}
              onChange={(e) => setRenameTitle(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") {
                  e.preventDefault();
                  handleConfirmRename();
                }
                if (e.key === "Escape") {
                  setConversationToRename(null);
                  setRenameTitle("");
                }
              }}
              placeholder="Nombre de la conversación"
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-sky-500 focus:border-transparent"
              autoFocus
            />
            <div className="flex justify-end gap-2 mt-4">
              <button
                type="button"
                onClick={() => !renaming && (setConversationToRename(null), setRenameTitle(""))}
                disabled={renaming}
                className="px-3 py-1.5 rounded-lg border border-slate-300 text-slate-700 text-sm font-medium hover:bg-slate-50 disabled:opacity-50"
              >
                Cancelar
              </button>
              <button
                type="button"
                onClick={handleConfirmRename}
                disabled={renaming || !renameTitle.trim()}
                className="px-3 py-1.5 rounded-lg bg-sky-600 text-white text-sm font-medium hover:bg-sky-700 disabled:opacity-50"
              >
                {renaming ? "Guardando…" : "Guardar"}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Modal system prompt (solo admin) */}
      {showSystemPromptModal && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/40"
          role="dialog"
          aria-modal="true"
          aria-labelledby="system-prompt-dialog-title"
          onClick={() => setShowSystemPromptModal(false)}
        >
          <div
            className="bg-white rounded-xl shadow-lg border border-slate-200 w-full max-w-2xl max-h-[85vh] flex flex-col"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between p-4 border-b border-slate-200">
              <h2 id="system-prompt-dialog-title" className="text-base font-semibold text-slate-800">
                System prompt de la conversación
              </h2>
              <button
                type="button"
                onClick={() => setShowSystemPromptModal(false)}
                className="p-1.5 rounded-lg text-slate-400 hover:text-slate-600 hover:bg-slate-100"
                aria-label="Cerrar"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
            <div className="p-4 overflow-y-auto flex-1 min-h-0">
              {loadingSystemPrompt ? (
                <p className="text-sm text-slate-500">Cargando…</p>
              ) : systemPromptText != null && systemPromptText !== "" ? (
                <pre className="text-xs text-slate-700 whitespace-pre-wrap font-sans bg-slate-50 rounded-lg p-4 border border-slate-200">
                  {systemPromptText}
                </pre>
              ) : (
                <p className="text-sm text-slate-500">No se pudo cargar el system prompt.</p>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Modal de confirmación de borrado */}
      {conversationToDelete && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/40"
          role="dialog"
          aria-modal="true"
          aria-labelledby="delete-dialog-title"
          onClick={() => !deleting && setConversationToDelete(null)}
        >
          <div
            className="bg-white rounded-xl shadow-lg border border-slate-200 w-full max-w-sm p-5"
            onClick={(e) => e.stopPropagation()}
          >
            <h2 id="delete-dialog-title" className="text-base font-semibold text-slate-800 mb-2">
              ¿Eliminar esta conversación?
            </h2>
            <p className="text-sm text-slate-600 mb-4">
              Se eliminará «{conversationToDelete.title}» del historial. Esta acción no se puede deshacer.
            </p>
            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={() => !deleting && setConversationToDelete(null)}
                disabled={deleting}
                className="px-3 py-1.5 rounded-lg border border-slate-300 text-slate-700 text-sm font-medium hover:bg-slate-50 disabled:opacity-50"
              >
                Cancelar
              </button>
              <button
                type="button"
                onClick={handleConfirmDelete}
                disabled={deleting}
                className="px-3 py-1.5 rounded-lg bg-red-600 text-white text-sm font-medium hover:bg-red-700 disabled:opacity-50"
              >
                {deleting ? "Eliminando…" : "Eliminar"}
              </button>
            </div>
          </div>
        </div>
      )}

    <div className="flex h-full gap-4 w-full max-w-[90rem] mx-auto px-2">
      {/* Columna izquierda: historial de conversaciones */}
      <div className="w-60 flex-shrink-0 flex flex-col rounded-xl border border-slate-200 bg-white overflow-hidden">
        <button
          type="button"
          onClick={openNewConversationModal}
          disabled={sending}
          className="m-2 flex items-center justify-center gap-2 py-2.5 px-3 rounded-lg border border-slate-200 text-slate-700 hover:bg-slate-50 font-medium text-sm transition-colors disabled:opacity-50"
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
          </svg>
          Nueva conversación
        </button>
        <div className="flex-1 overflow-y-auto border-t border-slate-200">
          {loadingList ? (
            <p className="p-3 text-slate-500 text-sm">Cargando…</p>
          ) : conversations.length === 0 ? (
            <p className="p-3 text-slate-400 text-sm">Sin conversaciones</p>
          ) : (
            <ul className="p-2 space-y-0.5">
              {conversations.map((c) => (
                <li key={c.id} className="group relative">
                  <button
                    type="button"
                    onClick={() => handleSelectConversation(c.id)}
                    className={`w-full text-left px-3 py-2.5 pr-14 rounded-lg text-sm transition-colors ${
                      currentId === c.id
                        ? "bg-sky-100 text-sky-800 font-medium"
                        : "text-slate-700 hover:bg-slate-100"
                    }`}
                  >
                    <span className="block truncate">{c.title || "Sin título"}</span>
                    <span className="block text-xs text-slate-500 mt-0.5">{formatConversationDate(c.updated_at)}</span>
                  </button>
                  <div className="absolute right-2 top-1/2 -translate-y-1/2 flex items-center gap-0.5 opacity-0 group-hover:opacity-100 transition-opacity">
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        openRenameModal(c);
                      }}
                      className="p-1 rounded text-slate-400 hover:text-sky-600 hover:bg-sky-50"
                      aria-label="Renombrar conversación"
                      title="Renombrar conversación"
                    >
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15.232 5.232l3.536 3.536m-2.036-5.036a2.5 2.5 0 113.536 3.536L6.5 21.036H3v-3.572L16.732 3.732z" />
                      </svg>
                    </button>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        setConversationToDelete({ id: c.id, title: c.title || "Sin título" });
                      }}
                      className="p-1 rounded text-slate-400 hover:text-red-600 hover:bg-red-50"
                      aria-label="Eliminar conversación"
                      title="Eliminar conversación"
                    >
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                      </svg>
                    </button>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>

      {/* Columna derecha: chat */}
      <div className="flex-1 flex flex-col min-w-0 rounded-xl border border-slate-200 bg-white overflow-hidden">
        {user?.username === "admin" && (
          <div className="flex justify-end px-3 py-1.5 border-b border-slate-100 bg-slate-50/50">
            <button
              type="button"
              onClick={openSystemPromptModal}
              className="text-xs text-slate-500 hover:text-slate-700 px-2 py-1 rounded border border-slate-200 bg-white hover:bg-slate-50 transition-colors"
              title="Ver system prompt de esta conversación"
            >
              System prompt
            </button>
          </div>
        )}
        {loadingDetail ? (
          <div className="flex-1 flex items-center justify-center text-slate-500">Cargando conversación…</div>
        ) : currentId == null && messages.length === 0 ? (
          <div className="flex-1 flex flex-col items-center justify-center p-8 text-center">
            <p className="text-slate-500 mb-4">Selecciona una conversación o inicia una nueva.</p>
            <button
              type="button"
              onClick={openNewConversationModal}
              disabled={sending}
              className="bg-sky-600 text-white px-4 py-2 rounded-lg font-medium hover:bg-sky-700 disabled:opacity-50"
            >
              Nueva conversación
            </button>
          </div>
        ) : (
          <>
            <div className="flex-1 overflow-y-auto p-4 space-y-4 min-h-0">
              {messages.length === 0 && (
                <p className="text-slate-400 text-sm">Escribe un mensaje para comenzar.</p>
              )}
              {messages.map((m, i) => (
                <div
                  key={i}
                  className={`flex ${m.role === "user" ? "justify-end" : "justify-start"} w-full`}
                >
                  <div
                    className={`group/bubble relative rounded-xl px-4 py-2 ${
                      m.role === "user"
                        ? "max-w-[85%] bg-sky-100 text-slate-800 border border-sky-200"
                        : "w-full max-w-full bg-slate-100 text-slate-800 border border-slate-200"
                    }`}
                  >
                    <button
                      type="button"
                      onClick={() => handleCopy(m.content, i)}
                      className="absolute top-2 right-2 p-1.5 rounded-md text-slate-400 hover:text-slate-600 hover:bg-white/60 opacity-0 group-hover/bubble:opacity-100 transition-opacity focus:opacity-100 focus:outline-none focus:ring-1 focus:ring-slate-300"
                      aria-label="Copiar"
                      title={copiedId === i ? "Copiado" : "Copiar"}
                    >
                      {copiedId === i ? (
                        <svg className="w-4 h-4 text-emerald-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                        </svg>
                      ) : (
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                        </svg>
                      )}
                    </button>
                    <div className="flex items-center justify-between gap-2 mb-1 pr-8">
                      <p className="text-xs font-medium text-slate-500">
                        {m.role === "user" ? "Tú" : "Asistente"}
                      </p>
                      {m.role === "assistant" && (
                        <div className="flex items-center gap-2">
                          <MarkdownModalButton content={m.content} />
                          <SourceInfoButton
                            hasRagSources={(m.sources?.length ?? 0) > 0}
                            toolsUsed={m.tools_used ?? []}
                            toolCalls={m.tool_calls ?? []}
                            sources={m.sources}
                            llmModel={m.llm_model}
                            llmProviderLabel={m.llm_provider_label}
                          />
                          {user?.is_staff && (m.tool_calls?.length ?? 0) > 0 && (
                            <ToolsInfoButton toolCalls={m.tool_calls ?? []} />
                          )}
                        </div>
                      )}
                    </div>
                    {m.role === "user" ? (
                      <p className="whitespace-pre-wrap text-sm">{m.content}</p>
                    ) : (
                      <MarkdownContent content={m.content} className="text-sm" />
                    )}
                  </div>
                </div>
              ))}
              {sending && (
                <div className="flex justify-start">
                  <div className="bg-slate-100 border border-slate-200 rounded-xl px-4 py-2">
                    <p className="text-slate-500 text-sm">Pensando…</p>
                  </div>
                </div>
              )}
              <div ref={bottomRef} />
            </div>

            {error && (
              <div className="px-4 pb-2">
                <p className="text-sm text-red-600 bg-red-50 px-3 py-2 rounded-lg" role="alert">
                  {error}
                </p>
              </div>
            )}

            <form onSubmit={handleSubmit} className="p-4 border-t border-slate-200 flex gap-2">
              <textarea
                ref={inputRef}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.shiftKey) {
                    e.preventDefault();
                    handleSubmit({ preventDefault: () => {} } as FormEvent<HTMLFormElement>);
                  }
                }}
                placeholder="Escribe tu mensaje…"
                rows={2}
                className="flex-1 px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-sky-500 focus:border-transparent resize-none"
                disabled={sending}
              />
              <button
                type="submit"
                disabled={sending || !input.trim()}
                className="bg-sky-600 text-white px-4 py-2 rounded-lg font-medium hover:bg-sky-700 transition-colors disabled:opacity-50 self-end"
              >
                Enviar
              </button>
            </form>
          </>
        )}
      </div>
    </div>
    </>
  );
}
