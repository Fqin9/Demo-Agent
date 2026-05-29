export type MessageRole = "user" | "assistant" | "system";

export interface ChatMessage {
  role: MessageRole;
  content: string;
}

export interface SessionInfo {
  session_id: string;
  title: string;
  created_at: string;
  updated_at: string;
  message_count: number;
}

export interface ToolInfo {
  name: string;
  description: string;
  parameters: Record<string, string>;
}

export interface ToolStep {
  index: number;
  tool: string;
  arguments: Record<string, unknown>;
  reason: string;
  observation: string;
  raw_response: string;
}

export interface ChatResponse {
  session_id: string;
  answer: string;
  steps: ToolStep[];
  stopped_by_limit: boolean;
}
