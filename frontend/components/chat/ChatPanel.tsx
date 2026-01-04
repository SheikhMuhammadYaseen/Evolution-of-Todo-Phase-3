'use client'

import { useState } from 'react'
import MessageList from './MessageList'
import MessageInput from './MessageInput'
import TypingIndicator from './TypingIndicator'
import { ChatMessage } from '@/types/chat'
import { ChatService } from '@/services/chat/chatService'
import { Alert } from '@/components/ui/Alert'
import Header from '@/components/Header'
import { useRouter } from 'next/navigation'

interface ChatPanelProps {
  userId: string
  accessToken: string
}

export default function ChatPanel({ userId, accessToken }: ChatPanelProps) {
  const router = useRouter()
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: '1',
      role: 'assistant',
      content: "Hi! I'm your todo assistant. Try saying 'Add task' or 'Show my tasks'",
      timestamp: new Date(),
    },
  ])
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleSendMessage = async (content: string) => {
    if (!content.trim()) return

    // Add user message
    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      role: 'user',
      content,
      timestamp: new Date(),
    }

    setMessages(prev => [...prev, userMessage])
    setIsLoading(true)
    setError(null)

    try {
      // Send to agent service
      const response = await ChatService.sendMessage(
        content,
        accessToken,
        userId
      )

      // Add assistant response
      const assistantMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response.response,
        timestamp: new Date(),
      }

      setMessages(prev => [...prev, assistantMessage])
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to send message')
      console.error('Chat error:', err)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-950 dark:to-gray-900">
      <Header />

      <main className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {/* Chat Title */}
        <div className="mb-6">
          <h1 className="text-2xl sm:text-3xl font-bold text-gray-900 dark:text-white">
            Todo Chat Assistant
          </h1>
          <p className="mt-1 text-sm text-gray-600 dark:text-gray-400">
            Manage tasks with natural language commands
          </p>
        </div>

        {/* Chat Container */}
        <div className="bg-white dark:bg-gray-900 rounded-2xl shadow-medium border border-gray-200 dark:border-gray-800 overflow-hidden">
          {/* Messages Area */}
          <div className="h-[calc(100vh-300px)] sm:h-[calc(100vh-280px)] overflow-y-auto">
            <div className="px-4 sm:px-6 py-6">
              <MessageList messages={messages} />
              {isLoading && <TypingIndicator />}
              {error && (
                <Alert type="error" className="mt-4">
                  {error}
                </Alert>
              )}
            </div>
          </div>

          {/* Input Area */}
          <div className="border-t border-gray-200 dark:border-gray-800 bg-gray-50/50 dark:bg-gray-900/50">
            <div className="px-4 sm:px-6 py-4">
              <MessageInput onSend={handleSendMessage} disabled={isLoading} />
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}
