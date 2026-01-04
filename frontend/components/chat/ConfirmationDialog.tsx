/**
 * Confirmation dialog component for destructive actions
 * MVP: Text-based confirmation in chat flow
 * Production: Would use ChatKit Button widgets with inline confirmation
 */
'use client';

/**
 * For MVP, confirmations are handled conversationally by the agent.
 * The agent will ask "Are you sure?" and wait for user response.
 *
 * In production with full ChatKit integration, this component would render
 * inline confirmation buttons using ChatKit Card and Button widgets:
 *
 * Example (production):
 * <Card
 *   title="Confirm Deletion"
 *   description="Are you sure you want to delete 'buy milk'?"
 * >
 *   <Button color="danger" onClick={handleConfirm}>Delete</Button>
 *   <Button color="secondary" onClick={handleCancel}>Cancel</Button>
 * </Card>
 *
 * For MVP, the agent handles this conversationally:
 * Agent: "Are you sure you want to delete 'buy milk'? Reply 'yes' to confirm or 'no' to cancel."
 * User: "yes"
 * Agent: "Task 'buy milk' has been deleted."
 */

interface ConfirmationDialogProps {
  message: string;
  onConfirm: () => void;
  onCancel: () => void;
}

export default function ConfirmationDialog({ message, onConfirm, onCancel }: ConfirmationDialogProps) {
  // MVP: Not used - confirmations handled by agent conversationally
  // Production: Would render inline buttons
  return null;
}
