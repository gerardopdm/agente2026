/**
 * API de autenticación — POST /auth/login/, GET /auth/me/, POST /auth/refresh/
 * Backend: Fase 1 (RNF-04, RNF-08).
 */

const BASE = "";

export interface LoginResponse {
  access: string;
  refresh: string;
}

export interface UserMe {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  role: { id: number; name: string; description: string } | null;
  is_staff: boolean;
}

export async function login(
  username: string,
  password: string
): Promise<LoginResponse> {
  const res = await fetch(`${BASE}/auth/login/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
    credentials: "include",
  });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new Error(
      data.detail || data.message || `Error de login (${res.status})`
    );
  }
  return res.json();
}

export async function refreshToken(refresh: string): Promise<{ access: string }> {
  const res = await fetch(`${BASE}/auth/refresh/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh }),
    credentials: "include",
  });
  if (!res.ok) throw new Error("Error al renovar token");
  return res.json();
}

export async function me(accessToken: string): Promise<UserMe> {
  const res = await fetch(`${BASE}/auth/me/`, {
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
    credentials: "include",
  });
  if (!res.ok) throw new Error("No autorizado");
  return res.json();
}
