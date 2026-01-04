/**
 * Phase III AI-Powered Todo Chatbot - TypeScript Types
 */

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

export interface AgentIntent {
  type: 'add_task' | 'view_tasks' | 'update_task' | 'delete_task' | 'mark_complete' | 'query_status';
  parameters: Record<string, any>;
}

export interface ConfirmationRequest {
  confirmationId: string;
  actionType: string;
  message: string;
  payload: Record<string, any>;
}

export interface ChatServiceResponse {
  response: string;
  conversationId: string;
}

export interface ChatError {
  message: string;
  code?: string;
}
