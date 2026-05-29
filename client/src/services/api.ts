import type { ChatMessage, ChatResponse, SessionInfo, ToolInfo } from "@/types";

async function readError(response: Response): Promise<string> {
  const fallback = response.statusText || `HTTP ${response.status}`;
  const text = await response.text().catch(() => "");

  try {
    const payload = JSON.parse(text) as { detail?: unknown };
    if (typeof payload.detail === "string") {
      return payload.detail;
    }
    if (payload.detail) {
      return JSON.stringify(payload.detail);
    }
  } catch {
    return text || fallback;
  }

  return fallback;
}

export async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(path, {
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
    ...options,
  });

  if (!response.ok) {
    throw new Error(await readError(response));
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

export function getHealth(): Promise<{ status: string; tools: number }> {
  return request("/api/health");
}

export function getTools(): Promise<ToolInfo[]> {
  return request("/api/tools");
}

export function getSessions(): Promise<SessionInfo[]> {
  return request("/api/sessions");
}

export function createSession(title = "新会话"): Promise<SessionInfo> {
  return request("/api/sessions", {
    method: "POST",
    body: JSON.stringify({ title }),
  });
}

export function getSessionMessages(sessionId: string): Promise<ChatMessage[]> {
  return request(`/api/sessions/${sessionId}/messages`);
}

export function deleteSession(sessionId: string): Promise<{ ok: boolean }> {
  return request(`/api/sessions/${sessionId}`, {
    method: "DELETE",
  });
}

export function postChat(message: string, sessionId: string | null): Promise<ChatResponse> {
  return request("/api/chat", {
    method: "POST",
    body: JSON.stringify({
      message,
      session_id: sessionId,
    }),
  });
}
