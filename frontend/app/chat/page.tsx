'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import ChatPanel from '@/components/chat/ChatPanel'
import Link from 'next/link'
import { Button } from '@/components/ui/Button'

export default function ChatPage() {
  const router = useRouter()
  const [isLoading, setIsLoading] = useState(true)
  const [token, setToken] = useState<string | null>(null)
  const [user, setUser] = useState<any>({})

  useEffect(() => {
    // Check authentication
    const accessToken = localStorage.getItem('access_token')
    setToken(accessToken)
    setIsLoading(false)

    if (accessToken) {
      try {
        const userStr = localStorage.getItem('user')
        if (userStr) {
          setUser(JSON.parse(userStr))
        }
      } catch (e) {
        console.error('Failed to parse user data:', e)
      }
    }

    if (!accessToken) {
      router.push('/signin')
    }
  }, [router])

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-950 dark:to-gray-900">
        <div className="flex flex-col items-center gap-4">
          <div className="h-10 w-10 animate-spin rounded-full border-4 border-primary-200 border-t-primary-600"></div>
          <p className="text-sm text-gray-600 dark:text-gray-400">Loading...</p>
        </div>
      </div>
    )
  }

  if (!token) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-950 dark:to-gray-900 px-4">
        <div className="text-center max-w-md">
          <div className="mb-6 flex justify-center">
            <div className="h-16 w-16 rounded-2xl bg-primary-100 dark:bg-primary-900/30 flex items-center justify-center">
              <svg className="w-8 h-8 text-primary-600 dark:text-primary-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
              </svg>
            </div>
          </div>
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">
            Sign in required
          </h2>
          <p className="text-gray-600 dark:text-gray-400 mb-6">
            Please sign in to access the todo chat assistant
          </p>
          <Button onClick={() => router.push('/signin')} className="w-full sm:w-auto">
            Go to sign in
          </Button>
        </div>
      </div>
    )
  }

  return <ChatPanel userId={user.email || 'user'} accessToken={token} />
}
