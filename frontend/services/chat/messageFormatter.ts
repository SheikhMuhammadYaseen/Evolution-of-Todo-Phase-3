/**
 * Message formatting utilities for displaying tasks in chat
 * Used by User Story 2 (View Tasks)
 */

export interface Task {
  id: string | number;
  title: string;
  description?: string;
  due_date?: string;
  status: 'complete' | 'incomplete' | boolean;
}

export class MessageFormatter {
  /**
   * Format a list of tasks for display in chat
   */
  static formatTaskList(tasks: Task[]): string {
    if (tasks.length === 0) {
      return "You don't have any tasks yet. Would you like to add one?";
    }

    const formattedTasks = tasks.map((task, index) => {
      const statusIcon = task.status === 'complete' || task.status === true ? '✓' : '○';
      const dueDateStr = task.due_date
        ? ` (due ${this.formatDueDate(task.due_date)})`
        : ' (no due date)';

      return `${index + 1}. ${statusIcon} ${task.title}${dueDateStr}`;
    });

    return `Here are your tasks:\n${formattedTasks.join('\n')}`;
  }

  /**
   * Format due date in human-readable form
   */
  static formatDueDate(dueDate: string): string {
    try {
      const date = new Date(dueDate);
      const today = new Date();
      const tomorrow = new Date(today);
      tomorrow.setDate(tomorrow.getDate() + 1);

      // Check if today
      if (date.toDateString() === today.toDateString()) {
        return 'today';
      }

      // Check if tomorrow
      if (date.toDateString() === tomorrow.toDateString()) {
        return 'tomorrow';
      }

      // Otherwise format as date
      return date.toLocaleDateString('en-US', {
        weekday: 'short',
        month: 'short',
        day: 'numeric',
      });
    } catch {
      return dueDate;
    }
  }

  /**
   * Format task count summary
   */
  static formatTaskSummary(total: number, completed: number, pending: number): string {
    return `You have ${total} tasks: ${completed} completed, ${pending} pending`;
  }
}
