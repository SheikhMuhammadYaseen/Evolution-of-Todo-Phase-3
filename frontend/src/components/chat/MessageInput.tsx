/**
 * Message input component with improved design and focus states
 */
'use client';

import { useState, KeyboardEvent, useRef } from 'react';

interface MessageInputProps {
  onSend: (message: string) => void;
  disabled?: boolean;
}

export default function MessageInput({ onSend, disabled }: MessageInputProps) {
  const [input, setInput] = useState('');
  const inputRef = useRef<HTMLInputElement>(null);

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
    <div className="flex gap-3">
      <input
        ref={inputRef}
        type="text"
        value={input}
        onChange={(e) => setInput(e.target.value)}
        onKeyPress={handleKeyPress}
        placeholder="Type a message... (e.g., 'Add buy groceries tomorrow')"
        disabled={disabled}
        className="flex-1 px-5 py-3 border-2 border-gray-300 dark:border-gray-600 rounded-xl
                   bg-white dark:bg-gray-800 text-gray-900 dark:text-white
                   focus:outline-none focus:border-blue-500 focus:ring-4 focus:ring-blue-500/20
                   disabled:opacity-50 disabled:cursor-not-allowed
                   transition-all duration-200 placeholder:text-gray-400 dark:placeholder:text-gray-500"
      />
      <button
        onClick={handleSend}
        disabled={disabled || !input.trim()}
        className="px-6 py-3 bg-gradient-to-r from-blue-600 to-blue-700 text-white
                   rounded-xl font-semibold shadow-md shadow-blue-500/30
                   hover:shadow-lg hover:shadow-blue-500/40 hover:from-blue-700 hover:to-blue-800
                   focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2
                   disabled:opacity-50 disabled:cursor-not-allowed disabled:shadow-none
                   transition-all duration-200 transform hover:scale-105 active:scale-95"
      >
        Send
      </button>
    </div>
  );
}
