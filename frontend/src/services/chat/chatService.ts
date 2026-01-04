/**
 * Chat service for communicating with agent service
 */
import { ChatServiceResponse, ChatError } from '@/types/chat';

const CHATBOT_SERVICE_URL = process.env.NEXT_PUBLIC_CHATBOT_SERVICE_URL || 'https://ys5555-cb-aibook.hf.space';

export class ChatService {
  /**
   * Send a message to the agent service
   */
  static async sendMessage(
    message: string,
    accessToken: string,
    userId: string,
    conversationId?: string
  ): Promise<ChatServiceResponse> {
    try {
      const response = await fetch(`${CHATBOT_SERVICE_URL}/chat/message`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-User-ID': userId,
          'X-JWT-Token': accessToken,
        },
        body: JSON.stringify({
          message,
          conversation_id: conversationId,
        }),
      });

      if (response.status === 401) {
        // Session expired - redirect to sign-in
        console.error('[ChatService] Authentication error - session expired', {
          status: 401,
          userId,
          timestamp: new Date().toISOString()
        });
        window.location.href = '/auth/signin?expired=true';
        throw new Error('Session expired');
      }

      if (response.status === 408) {
        // Request timeout
        console.warn('[ChatService] Request timed out', {
          status: 408,
          userId,
          message: message.substring(0, 100),
          timestamp: new Date().toISOString()
        });
        throw new Error('Request timed out. Please try again.');
      }

      if (response.status === 429) {
        // Rate limit
        console.warn('[ChatService] Rate limit exceeded', {
          status: 429,
          userId,
          timestamp: new Date().toISOString()
        });
        throw new Error('Too many requests. Please wait a moment and try again.');
      }

      if (response.status === 503) {
        // Service unavailable
        console.error('[ChatService] Service unavailable', {
          status: 503,
          userId,
          timestamp: new Date().toISOString()
        });
        throw new Error('Service is temporarily unavailable. Please try again in a moment.');
      }

      if (!response.ok) {
        const error = await response.json();
        console.error('[ChatService] Request failed', {
          status: response.status,
          userId,
          error: error.detail,
          timestamp: new Date().toISOString()
        });
        throw new Error(error.detail || 'Failed to send message');
      }

      return await response.json();
    } catch (error) {
      // Log error with context but don't expose details to user
      console.error('[ChatService] Error sending message', {
        error: error instanceof Error ? error.message : String(error),
        userId,
        timestamp: new Date().toISOString()
      });
      throw error;
    }
  }

  /**
   * Initialize ChatKit session
   */
  static async initChatSession(accessToken: string): Promise<{ client_secret: string }> {
    try {
      const response = await fetch('/api/chat/init', {
        headers: {
          'Authorization': `Bearer ${accessToken}`,
        },
      });

      if (!response.ok) {
        throw new Error('Failed to initialize chat session');
      }

      return await response.json();
    } catch (error) {
      console.error('Chat init error:', error);
      throw error;
    }
  }
}
