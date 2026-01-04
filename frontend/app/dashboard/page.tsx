'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import { ApiClient } from '@/lib/api-client'
import { Task, TaskCreate } from '@/lib/types'
import TaskList from '@/components/TaskList'
import TaskForm from '@/components/TaskForm'
import Header from '@/components/Header'
import { Alert } from '@/components/ui/Alert'

export default function DashboardPage() {
  const router = useRouter()
  const [tasks, setTasks] = useState<Task[]>([])
  const [loading, setLoading] = useState(true)
  const [submitLoading, setSubmitLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    const token = localStorage.getItem('access_token')

    if (!token) {
      router.push('/signin')
      return
    }

    loadTasks(token)
  }, [router])

  const loadTasks = async (token: string) => {
    try {
      setLoading(true)
      const taskList = await ApiClient.get<Task[]>('/api/tasks', token)
      setTasks(taskList)
    } catch (err: any) {
      if (err.message.includes('Invalid') || err.message.includes('expired')) {
        localStorage.removeItem('access_token')
        router.push('/signin')
      } else {
        setError('Failed to load tasks')
      }
    } finally {
      setLoading(false)
    }
  }

  const handleAddTask = async (taskData: TaskCreate) => {
    const token = localStorage.getItem('access_token')
    if (!token) return

    try {
      setSubmitLoading(true)
      const newTask = await ApiClient.post<Task>('/api/tasks', taskData, token)
      setTasks([newTask, ...tasks])
      setError('')
    } catch (err: any) {
      setError(err.message || 'Failed to create task')
    } finally {
      setSubmitLoading(false)
    }
  }

  const handleToggle = async (id: number) => {
    const token = localStorage.getItem('access_token')
    if (!token) return

    try {
      const updatedTask = await ApiClient.patch<Task>(
        `/api/tasks/${id}/complete`,
        token
      )
      setTasks(tasks.map((t) => (t.id === id ? updatedTask : t)))
      setError('')
    } catch (err: any) {
      setError(err.message || 'Failed to update task')
    }
  }

  const handleUpdate = async (id: number, title: string, description?: string) => {
    const token = localStorage.getItem('access_token')
    if (!token) return

    try {
      const updatedTask = await ApiClient.put<Task>(
        `/api/tasks/${id}`,
        { title, description },
        token
      )
      setTasks(tasks.map((t) => (t.id === id ? updatedTask : t)))
      setError('')
    } catch (err: any) {
      setError(err.message || 'Failed to update task')
    }
  }

  const handleDelete = async (id: number) => {
    const token = localStorage.getItem('access_token')
    if (!token) return

    try {
      await ApiClient.delete(`/api/tasks/${id}`, token)
      setTasks(tasks.filter((t) => t.id !== id))
      setError('')
    } catch (err: any) {
      setError(err.message || 'Failed to delete task')
    }
  }

  if (loading) {
    return (
      <div>
        <Header />
        <div className="flex min-h-screen items-center justify-center">
          <div className="flex flex-col items-center gap-4">
            <div className="h-10 w-10 animate-spin rounded-full border-4 border-primary-200 border-t-primary-600"></div>
            <p className="text-sm text-gray-600 dark:text-gray-400">Loading your tasks...</p>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-950 dark:to-gray-900">
      <Header />

      <main className="mx-auto max-w-4xl px-4 py-8 sm:px-6 lg:px-8">
        {error && (
          <Alert type="error" className="mb-6 animate-slide-down">
            {error}
          </Alert>
        )}

        <div className="space-y-6">
          <div className="animate-slide-up" style={{ animationDelay: '0.1s' }}>
            <TaskForm onSubmit={handleAddTask} loading={submitLoading} />
          </div>

          <div className="animate-slide-up" style={{ animationDelay: '0.2s' }}>
            <div className="mb-4">
              <h2 className="text-2xl font-bold text-gray-900 dark:text-white">
                Your Tasks
              </h2>
              <p className="mt-1 text-sm text-gray-600 dark:text-gray-400">
                {tasks.length === 0
                  ? 'No tasks yet. Create one above!'
                  : `${tasks.length} task${tasks.length !== 1 ? 's' : ''} in your list`}
              </p>
            </div>
            <TaskList
              tasks={tasks}
              onToggle={handleToggle}
              onUpdate={handleUpdate}
              onDelete={handleDelete}
            />
          </div>
        </div>
      </main>
    </div>
  )
}
