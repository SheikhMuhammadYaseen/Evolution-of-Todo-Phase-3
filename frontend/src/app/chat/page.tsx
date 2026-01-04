/**
 * Chat page component
 * MVP: Simplified without full Better Auth integration
 */
'use client';

import { useState, useEffect } from 'react';
import ChatPanel from '@/components/chat/ChatPanel';

export default function ChatPage() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [userId, setUserId] = useState('');
  const [accessToken, setAccessToken] = useState('');
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // MVP: Simulate authentication check
    // In production, this would use Better Auth's useSession hook
    const checkAuth = async () => {
      try {
        // For MVP, use mock auth
        // TODO: Replace with Better Auth integration
        const mockUserId = 'user_' + Math.random().toString(36).substring(7);
        const mockToken = 'token_' + Math.random().toString(36).substring(7);

        setUserId(mockUserId);
        setAccessToken(mockToken);
        setIsAuthenticated(true);
      } catch (error) {
        console.error('Auth error:', error);
        setIsAuthenticated(false);
      } finally {
        setIsLoading(false);
      }
    };

    checkAuth();
  }, []);

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600 dark:text-gray-400">Loading chat...</p>
        </div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-center">
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-4">
            Authentication Required
          </h2>
          <p className="text-gray-600 dark:text-gray-400 mb-6">
            Please sign in to access the todo chat assistant
          </p>
          <a
            href="/auth/signin"
            className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            Sign In
          </a>
        </div>
      </div>
    );
  }

  return <ChatPanel userId={userId} accessToken={accessToken} />;
}
