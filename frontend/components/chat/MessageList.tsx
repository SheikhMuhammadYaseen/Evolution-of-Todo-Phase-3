/**
 * Message list component - displays chat history
 */
'use client';

import { ChatMessage as ChatMessageType } from '@/types/chat';
import ChatMessage from './ChatMessage';

interface MessageListProps {
  messages: ChatMessageType[];
}

export default function MessageList({ messages }: MessageListProps) {
  return (
    <div className="space-y-4 pb-4">
      {messages.map((message, index) => (
        <div
          key={message.id}
          className="animate-slide-up"
          style={{ animationDelay: `${index * 50}ms` }}
        >
          <ChatMessage message={message} />
        </div>
      ))}
    </div>
  );
}
