'use client'

import { Task } from '@/lib/types'
import { useState } from 'react'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Textarea } from '@/components/ui/Textarea'

interface TaskItemProps {
  task: Task
  onToggle: (id: number) => Promise<void>
  onUpdate: (id: number, title: string, description?: string) => Promise<void>
  onDelete: (id: number) => Promise<void>
}

export default function TaskItem({ task, onToggle, onUpdate, onDelete }: TaskItemProps) {
  const [isEditing, setIsEditing] = useState(false)
  const [editTitle, setEditTitle] = useState(task.title)
  const [editDescription, setEditDescription] = useState(task.description || '')
  const [isDeleting, setIsDeleting] = useState(false)

  const handleSave = async () => {
    if (editTitle.trim()) {
      await onUpdate(task.id, editTitle, editDescription)
      setIsEditing(false)
    }
  }

  const handleCancel = () => {
    setEditTitle(task.title)
    setEditDescription(task.description || '')
    setIsEditing(false)
  }

  const handleDelete = async () => {
    if (!confirm('Are you sure you want to delete this task?')) return
    setIsDeleting(true)
    try {
      await onDelete(task.id)
    } finally {
      setIsDeleting(false)
    }
  }

  if (isEditing) {
    return (
      <div className="rounded-2xl bg-white dark:bg-gray-900 p-6 shadow-soft border border-gray-200 dark:border-gray-800 animate-fade-in">
        <div className="space-y-4">
          <Input
            type="text"
            label="Title"
            value={editTitle}
            onChange={(e) => setEditTitle(e.target.value)}
            maxLength={500}
            placeholder="Task title"
          />
          <Textarea
            label="Description"
            value={editDescription}
            onChange={(e) => setEditDescription(e.target.value)}
            maxLength={10000}
            rows={2}
            placeholder="Task description (optional)"
          />
          <div className="flex gap-3">
            <Button onClick={handleSave} className="flex-1">
              Save
            </Button>
            <Button variant="secondary" onClick={handleCancel} className="flex-1">
              Cancel
            </Button>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div
      className={`group rounded-2xl bg-white dark:bg-gray-900 p-5 shadow-sm border border-gray-200/60 dark:border-gray-800/60 transition-all duration-300 hover:shadow-md hover:border-primary-200 dark:hover:border-primary-900/40 ${
        isDeleting ? 'opacity-0 scale-95' : ''
      } ${task.status ? 'bg-gray-50/50 dark:bg-gray-900/50' : ''}`}
    >
      <div className="flex items-start gap-4">
        <label className="flex items-center pt-1 cursor-pointer relative">
          <input
            type="checkbox"
            checked={task.status}
            onChange={() => onToggle(task.id)}
            className="peer sr-only"
          />
          <div className="w-5 h-5 rounded-lg border-2 border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 transition-all duration-200 peer-checked:bg-success-500 peer-checked:border-success-500 peer-hover:border-success-400 dark:peer-hover:border-success-500 flex items-center justify-center">
            <svg
              className={`w-3.5 h-3.5 text-white transition-all duration-200 ${
                task.status ? 'scale-100 opacity-100' : 'scale-50 opacity-0'
              }`}
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              strokeWidth={3}
            >
              <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
            </svg>
          </div>
        </label>

        <div className="flex-1 min-w-0">
          <h3
            className={`font-medium text-base leading-relaxed transition-all duration-200 ${
              task.status
                ? 'text-gray-400 dark:text-gray-500 line-through decoration-gray-300 dark:decoration-gray-600'
                : 'text-gray-900 dark:text-white'
            }`}
          >
            {task.title}
          </h3>

          {task.description && (
            <p
              className={`mt-2 text-sm leading-relaxed transition-all duration-200 ${
                task.status ? 'text-gray-400 dark:text-gray-600' : 'text-gray-600 dark:text-gray-400'
              }`}
            >
              {task.description}
            </p>
          )}

          <div className="mt-3 flex items-center gap-2">
            <time className="text-xs text-gray-400 dark:text-gray-500">
              {new Date(task.created_at).toLocaleDateString(undefined, {
                month: 'short',
                day: 'numeric',
                year: 'numeric'
              })}
            </time>
            {task.status && (
              <span className="inline-flex items-center text-xs font-medium text-success-600 dark:text-success-400 bg-success-50 dark:bg-success-900/20 px-2 py-0.5 rounded-full">
                Complete
              </span>
            )}
          </div>
        </div>

        <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity duration-200 sm:opacity-0">
          <button
            onClick={() => setIsEditing(true)}
            className="p-2 text-gray-400 hover:text-primary-600 hover:bg-primary-50 dark:hover:bg-primary-900/20 rounded-lg transition-all duration-200 hover:scale-110 active:scale-95"
            aria-label="Edit task"
          >
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
            </svg>
          </button>
          <button
            onClick={handleDelete}
            disabled={isDeleting}
            className="p-2 text-gray-400 hover:text-danger-600 hover:bg-danger-50 dark:hover:bg-danger-900/20 rounded-lg transition-all duration-200 hover:scale-110 active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100"
            aria-label="Delete task"
          >
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
            </svg>
          </button>
        </div>
      </div>
    </div>
  )
}
