import { reactive } from "vue";

import {
  createSession,
  deleteSession,
  getHealth,
  getSessionMessages,
  getSessions,
  getTools,
  postChat,
} from "@/services/api";
import type { ChatMessage, SessionInfo, ToolInfo, ToolStep } from "@/types";

const STORAGE_KEY = "demo-agent-session";

interface AgentState {
  sessionId: string | null;
  booted: boolean;
  isSending: boolean;
  isCreatingSession: boolean;
  connection: {
    text: string;
    ok: boolean;
  };
  sessions: SessionInfo[];
  tools: ToolInfo[];
  messages: ChatMessage[];
  steps: ToolStep[];
}

export const agentState = reactive<AgentState>({
  sessionId: localStorage.getItem(STORAGE_KEY),
  booted: false,
  isSending: false,
  isCreatingSession: false,
  connection: {
    text: "连接中",
    ok: true,
  },
  sessions: [],
  tools: [],
  messages: [],
  steps: [],
});

function saveSession(sessionId: string | null): void {
  agentState.sessionId = sessionId;

  if (sessionId) {
    localStorage.setItem(STORAGE_KEY, sessionId);
  } else {
    localStorage.removeItem(STORAGE_KEY);
  }
}

function setSystemMessage(content: string): void {
  agentState.messages = [{ role: "system", content }];
}

function setConnection(text: string, ok: boolean): void {
  agentState.connection = { text, ok };
}

export async function loadTools(): Promise<void> {
  agentState.tools = await getTools();
}

export async function loadSessions(): Promise<void> {
  agentState.sessions = await getSessions();
}

export async function loadHistory(sessionId: string): Promise<void> {
  try {
    const messages = await getSessionMessages(sessionId);
    agentState.messages = messages.length
      ? messages
      : [{ role: "system", content: "新会话已准备好" }];
  } catch {
    saveSession(null);
    agentState.steps = [];
    setSystemMessage("会话不存在，已准备新会话");
    await loadSessions();
  }
}

export async function selectSession(sessionId: string): Promise<void> {
  if (agentState.sessionId === sessionId) {
    return;
  }

  saveSession(sessionId);
  agentState.steps = [];
  await loadHistory(sessionId);
}

export async function createNewSession(): Promise<void> {
  agentState.isCreatingSession = true;

  try {
    const session = await createSession();
    saveSession(session.session_id);
    agentState.steps = [];
    setSystemMessage("新会话已创建");
    await loadSessions();
  } finally {
    agentState.isCreatingSession = false;
  }
}

export async function removeSession(sessionId: string): Promise<void> {
  await deleteSession(sessionId);

  if (agentState.sessionId === sessionId) {
    saveSession(null);
    agentState.steps = [];
    setSystemMessage("会话已删除");
  }

  await loadSessions();
}

export async function sendMessage(content: string): Promise<void> {
  const message = content.trim();
  if (!message || agentState.isSending) {
    return;
  }

  agentState.isSending = true;
  agentState.steps = [];
  agentState.messages.push({ role: "user", content: message });

  try {
    const result = await postChat(message, agentState.sessionId);
    saveSession(result.session_id);
    agentState.messages.push({
      role: "assistant",
      content: result.answer || "已完成",
    });
    agentState.steps = result.steps ?? [];
    setConnection("已连接", true);
    await loadSessions();
  } catch (error) {
    const reason = error instanceof Error ? error.message : "未知错误";
    agentState.messages.push({
      role: "system",
      content: `请求失败：${reason}`,
    });
    setConnection("后端异常", false);
  } finally {
    agentState.isSending = false;
  }
}

export async function boot(): Promise<void> {
  if (agentState.booted) {
    return;
  }

  try {
    await getHealth();
    setConnection("已连接", true);
    await Promise.all([loadTools(), loadSessions()]);

    if (agentState.sessionId) {
      await loadHistory(agentState.sessionId);
    } else {
      setSystemMessage("Demo Agent");
    }
  } catch (error) {
    const reason = error instanceof Error ? error.message : "未知错误";
    setConnection("连接失败", false);
    setSystemMessage(`无法连接后端：${reason}`);
  } finally {
    agentState.booted = true;
  }
}
