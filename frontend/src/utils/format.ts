/** Formatting utility functions. */

export function formatDuration(seconds: number | null): string {
  if (seconds === null || seconds === 0) return '--';
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  const s = seconds % 60;
  if (h > 0) return `${h}h ${m}m`;
  if (m > 0) return `${m}m ${s}s`;
  return `${s}s`;
}

export function formatTimestamp(seconds: number): string {
  const m = Math.floor(seconds / 60);
  const s = Math.floor(seconds % 60);
  return `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
}

export function statusColor(status: string): string {
  const map: Record<string, string> = {
    uploading: 'badge-pending',
    processing: 'badge-processing',
    transcribing: 'badge-processing',
    summarizing: 'badge-processing',
    completed: 'badge-completed',
    failed: 'badge-failed',
    pending: 'badge-pending',
    in_progress: 'badge-processing',
    cancelled: 'badge-failed',
  };
  return map[status] || 'badge';
}

export function priorityColor(priority: string): string {
  const map: Record<string, string> = {
    low: 'text-gray-500',
    medium: 'text-blue-600',
    high: 'text-orange-600',
    critical: 'text-red-600 font-bold',
  };
  return map[priority] || '';
}
