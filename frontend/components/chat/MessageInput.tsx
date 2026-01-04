/**
 * Message input component with send button
 */
'use client';

import { useState, KeyboardEvent } from 'react';

interface MessageInputProps {
  onSend: (message: string) => void;
  disabled?: boolean;
}

export default function MessageInput({ onSend, disabled }: MessageInputProps) {
  const [input, setInput] = useState('');

  const handleSend = () => {
    if (input.trim() && !disabled) {
      onSend(input.trim());
      setInput('');
    }
  };

  const handleKeyPress = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="flex gap-3 items-end">
      <div className="flex-1 relative">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Type a message... (e.g., 'Add buy groceries')"
          disabled={disabled}
          className="w-full px-4 py-3 pr-4 border border-gray-300 dark:border-gray-600 rounded-xl
                     bg-white dark:bg-gray-800 text-gray-900 dark:text-white placeholder:text-gray-400
                     focus:outline-none focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500
                     transition-all duration-200 hover:border-gray-400 dark:hover:border-gray-500
                     disabled:opacity-50 disabled:cursor-not-allowed resize-none shadow-sm"
        />
      </div>
      <button
        onClick={handleSend}
        disabled={disabled || !input.trim()}
        className="px-5 py-3 bg-primary-600 text-white rounded-xl font-medium
                   hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-primary-500/20
                   disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200
                   hover:shadow-lg hover:-translate-y-0.5 active:translate-y-0
                   disabled:hover:shadow-none disabled:hover:translate-y-0
                   flex items-center gap-2 whitespace-nowrap shadow-md"
      >
        <span className="hidden sm:inline">Send</span>
        <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
        </svg>
      </button>
    </div>
  );
}
