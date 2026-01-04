'use client'

import { useState } from 'react'
import { TaskCreate } from '@/lib/types'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Textarea } from '@/components/ui/Textarea'
import { Card, CardHeader, CardTitle } from '@/components/ui/Card'

interface TaskFormProps {
  onSubmit: (task: TaskCreate) => Promise<void>
  loading: boolean
}

export default function TaskForm({ onSubmit, loading }: TaskFormProps) {
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    await onSubmit({ title, description: description || undefined })

    // Reset form
    setTitle('')
    setDescription('')
  }

  return (
    <Card className="animate-slide-up border-primary-100 dark:border-primary-900/30 shadow-md">
      <CardHeader className="pb-3">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg bg-primary-100 dark:bg-primary-900/30 flex items-center justify-center">
            <svg className="w-4 h-4 text-primary-600 dark:text-primary-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
            </svg>
          </div>
          <CardTitle className="text-lg">Add new task</CardTitle>
        </div>
      </CardHeader>
      <form onSubmit={handleSubmit} className="space-y-4">
        <Input
          id="title"
          type="text"
          label="What needs to be done?"
          required
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="Buy groceries, finish report, etc."
          maxLength={500}
          className="text-base"
        />

        <Textarea
          id="description"
          label="Description (optional)"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="Add details, deadline, or notes..."
          rows={2}
          maxLength={10000}
          className="resize-none"
        />

        <div className="pt-2">
          <Button
            type="submit"
            isLoading={loading}
            disabled={!title.trim()}
            className="w-full font-medium shadow-lg shadow-primary-500/20 hover:shadow-xl hover:shadow-primary-500/30"
          >
            {loading ? 'Adding...' : 'Add task'}
          </Button>
        </div>
      </form>
    </Card>
  )
}
