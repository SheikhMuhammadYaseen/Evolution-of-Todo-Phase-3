export default function EmptyState() {
  return (
    <div className="rounded-2xl border-2 border-dashed border-gray-200 dark:border-gray-800 bg-gradient-to-br from-gray-50/80 to-gray-100/80 dark:from-gray-900/50 dark:to-gray-950/50 p-12 text-center">
      <div className="mx-auto mb-6 flex h-20 w-20 items-center justify-center rounded-2xl bg-gradient-to-br from-primary-100 to-primary-200 dark:from-primary-900/40 dark:to-primary-800/40 shadow-sm">
        <svg className="h-10 w-10 text-primary-600 dark:text-primary-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
        </svg>
      </div>
      <h3 className="text-xl font-semibold text-gray-900 dark:text-white">Your list is empty</h3>
      <p className="mt-3 text-sm leading-relaxed text-gray-600 dark:text-gray-400 max-w-xs mx-auto">
        Time to get things done! Add your first task above and start building momentum.
      </p>
      <div className="mt-6 flex items-center justify-center gap-2 text-xs text-gray-400 dark:text-gray-500">
        <span className="w-1.5 h-1.5 rounded-full bg-primary-400"></span>
        <span>Tip: Be specific with task titles for better clarity</span>
      </div>
    </div>
  )
}
