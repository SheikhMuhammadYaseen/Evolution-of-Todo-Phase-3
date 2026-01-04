import { ReactNode } from 'react'

interface AlertProps {
  type?: 'success' | 'error' | 'info'
  children: ReactNode
  className?: string
}

export const Alert = ({ type = 'info', children, className = '' }: AlertProps) => {
  const baseClasses = 'rounded-xl p-4 animate-fade-in'

  const typeClasses = {
    success: 'bg-success-50 text-success-700 dark:bg-success-900/20 dark:text-success-400',
    error: 'bg-danger-50 text-danger-700 dark:bg-danger-900/20 dark:text-danger-400',
    info: 'bg-primary-50 text-primary-700 dark:bg-primary-900/20 dark:text-primary-400',
  }

  const icons = {
    success: (
      <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
      </svg>
    ),
    error: (
      <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
      </svg>
    ),
    info: (
      <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
      </svg>
    ),
  }

  return (
    <div className={`${baseClasses} ${typeClasses[type]} ${className}`}>
      <div className="flex items-start gap-3">
        <span className="flex-shrink-0">{icons[type]}</span>
        <span className="text-sm font-medium">{children}</span>
      </div>
    </div>
  )
}
