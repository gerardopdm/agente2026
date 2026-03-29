/**
 * API de chat — POST /api/chat/test-llm/ (Fase 2).
 * Requisitos backend: RF-06, RNF-05.
 */

const BASE = "";

export interface TestLlmResponse {
  response: string;
  connection_id: number;
  model: string;
}

export interface TestLlmError {
  error: string;
}

export async function testLlm(
  accessToken: string,
  message: string,
  connectionId?: number
): Promise<TestLlmResponse> {
  const body: { message: string; connection_id?: number } = { message: message.trim() };
  if (connectionId != null && connectionId > 0) body.connection_id = connectionId;

  const res = await fetch(`${BASE}/api/chat/test-llm/`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${accessToken}`,
    },
    body: JSON.stringify(body),
    credentials: "include",
  });

  const data = await res.json().catch(() => ({}));

  if (!res.ok) {
    const err = (data as TestLlmError).error || `Error (${res.status})`;
    throw new Error(err);
  }

  return data as TestLlmResponse;
}
