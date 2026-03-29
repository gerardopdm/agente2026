/**
 * API de conversaciones (Fase 4).
 * GET/POST /api/conversations/, GET /api/conversations/{id}/, POST /api/conversations/{id}/messages/
 */

const BASE = "";

export interface ConversationListItem {
  id: number;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface ToolCallFromApi {
  name: string;
  args: Record<string, unknown>;
}

export interface MessageFromApi {
  id: number;
  role: string;
  content: string;
  created_at: string;
  metadata: {
    sources?: SourceFromApi[];
    tools_used?: string[];
    /** Invocaciones con nombre y argumentos (solo para admin). */
    tool_calls?: ToolCallFromApi[];
    llm_model?: string;
    llm_provider_label?: string;
  };
}

export interface SourceFromApi {
  source: string;
  section?: string;
  page?: number;
  content?: string;
  /** Similitud (0–1) si está disponible; si es distancia, el backend puede normalizar. */
  score?: number;
}

export interface ConversationDetail extends ConversationListItem {
  messages: MessageFromApi[];
}

export interface SendMessageResponse {
  message: MessageFromApi;
  content: string;
  sources: SourceFromApi[];
  tools_used: string[];
  tool_calls?: ToolCallFromApi[];
  llm_model?: string;
  llm_provider_label?: string;
}

export async function listConversations(
  accessToken: string
): Promise<ConversationListItem[]> {
  const res = await fetch(`${BASE}/api/conversations/`, {
    headers: { Authorization: `Bearer ${accessToken}` },
    credentials: "include",
  });
  if (!res.ok) throw new Error("Error al listar conversaciones");
  return res.json();
}

export async function createConversation(
  accessToken: string,
  title?: string
): Promise<ConversationDetail> {
  const res = await fetch(`${BASE}/api/conversations/`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${accessToken}`,
    },
    body: JSON.stringify({ title: title || "Nueva conversación" }),
    credentials: "include",
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error((data as { error?: string }).error || "Error al crear");
  return data as ConversationDetail;
}

export async function getConversation(
  accessToken: string,
  id: number
): Promise<ConversationDetail> {
  const res = await fetch(`${BASE}/api/conversations/${id}/`, {
    headers: { Authorization: `Bearer ${accessToken}` },
    credentials: "include",
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error((data as { error?: string }).error || "Error al cargar");
  return data as ConversationDetail;
}

export async function sendMessage(
  accessToken: string,
  conversationId: number,
  content: string
): Promise<SendMessageResponse> {
  const res = await fetch(`${BASE}/api/conversations/${conversationId}/messages/`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${accessToken}`,
    },
    body: JSON.stringify({ content }),
    credentials: "include",
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error((data as { error?: string }).error || "Error al enviar");
  return data as SendMessageResponse;
}

/** Actualizar título de una conversación (PATCH). */
export async function updateConversation(
  accessToken: string,
  id: number,
  title: string
): Promise<ConversationListItem> {
  const res = await fetch(`${BASE}/api/conversations/${id}/`, {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${accessToken}`,
    },
    body: JSON.stringify({ title: title.trim() || "Sin título" }),
    credentials: "include",
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error((data as { error?: string }).error || "Error al actualizar");
  return data as ConversationListItem;
}

/** System prompt usado por el agente. Solo disponible para usuario admin. */
export async function getSystemPrompt(accessToken: string): Promise<{ system_prompt: string }> {
  const res = await fetch(`${BASE}/api/conversations/system-prompt/`, {
    headers: { Authorization: `Bearer ${accessToken}` },
    credentials: "include",
  });
  const data = await res.json().catch(() => ({}));
  if (res.status === 403) throw new Error((data as { error?: string }).error || "No autorizado");
  if (!res.ok) throw new Error((data as { error?: string }).error || "Error al obtener system prompt");
  return data as { system_prompt: string };
}

/** Borrado lógico de una conversación. Requiere confirmación en UI. */
export async function deleteConversation(
  accessToken: string,
  id: number
): Promise<void> {
  const res = await fetch(`${BASE}/api/conversations/${id}/`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${accessToken}` },
    credentials: "include",
  });
  if (res.status === 404) {
    const data = await res.json().catch(() => ({}));
    throw new Error((data as { error?: string }).error || "Conversación no encontrada");
  }
  if (!res.ok) throw new Error("Error al eliminar la conversación");
}
