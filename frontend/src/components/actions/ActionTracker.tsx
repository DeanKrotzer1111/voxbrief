import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  ListChecks,
  CheckCircle2,
  Clock,
  AlertCircle,
  ChevronDown,
} from 'lucide-react';
import api from '../../services/api';
import { statusColor, priorityColor } from '../../utils/format';
import type {
  ActionItem,
  ActionItemStatus,
  PaginatedResponse,
} from '../../types';

export default function ActionTracker() {
  const queryClient = useQueryClient();
  const [statusFilter, setStatusFilter] = useState<ActionItemStatus | ''>('');
  const [page, setPage] = useState(1);

  const { data, isLoading } = useQuery({
    queryKey: ['actions', page, statusFilter],
    queryFn: async () => {
      const params: Record<string, string | number> = { page, per_page: 20 };
      if (statusFilter) params.status_filter = statusFilter;
      const { data } = await api.get<PaginatedResponse<ActionItem>>(
        '/actions',
        { params },
      );
      return data;
    },
  });

  const updateMutation = useMutation({
    mutationFn: async ({
      id,
      status,
    }: {
      id: number;
      status: ActionItemStatus;
    }) => {
      await api.patch(`/actions/${id}`, { status });
    },
    onSuccess: () =>
      queryClient.invalidateQueries({ queryKey: ['actions'] }),
  });

  const statusCounts = {
    pending: 0,
    in_progress: 0,
    completed: 0,
    cancelled: 0,
  };
  data?.items.forEach((item) => {
    statusCounts[item.status]++;
  });

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Action Items</h1>
        <p className="text-sm text-gray-500">
          Track and manage commitments across all meetings
        </p>
      </div>

      {/* Stats */}
      <div className="mb-6 grid grid-cols-4 gap-4">
        {[
          {
            label: 'Pending',
            value: statusCounts.pending,
            icon: Clock,
            color: 'text-yellow-600',
          },
          {
            label: 'In Progress',
            value: statusCounts.in_progress,
            icon: AlertCircle,
            color: 'text-blue-600',
          },
          {
            label: 'Completed',
            value: statusCounts.completed,
            icon: CheckCircle2,
            color: 'text-green-600',
          },
          {
            label: 'Total',
            value: data?.total ?? 0,
            icon: ListChecks,
            color: 'text-gray-600',
          },
        ].map((stat) => (
          <div key={stat.label} className="card flex items-center gap-3">
            <stat.icon className={`h-8 w-8 ${stat.color}`} />
            <div>
              <p className="text-2xl font-bold text-gray-900">{stat.value}</p>
              <p className="text-xs text-gray-500">{stat.label}</p>
            </div>
          </div>
        ))}
      </div>

      {/* Filter */}
      <div className="mb-4">
        <select
          className="input w-48"
          value={statusFilter}
          onChange={(e) => {
            setStatusFilter(e.target.value as ActionItemStatus | '');
            setPage(1);
          }}
        >
          <option value="">All statuses</option>
          <option value="pending">Pending</option>
          <option value="in_progress">In Progress</option>
          <option value="completed">Completed</option>
          <option value="cancelled">Cancelled</option>
        </select>
      </div>

      {/* Action items table */}
      {isLoading ? (
        <div className="py-12 text-center text-gray-500">Loading...</div>
      ) : (
        <div className="card overflow-hidden p-0">
          <table className="w-full">
            <thead>
              <tr className="border-b bg-gray-50 text-left text-xs font-medium uppercase tracking-wider text-gray-500">
                <th className="px-6 py-3">Title</th>
                <th className="px-6 py-3">Status</th>
                <th className="px-6 py-3">Priority</th>
                <th className="px-6 py-3">Assignee</th>
                <th className="px-6 py-3">Due Date</th>
                <th className="px-6 py-3">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {data?.items.map((item) => (
                <tr key={item.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4">
                    <p className="font-medium text-gray-900">{item.title}</p>
                    {item.description && (
                      <p className="mt-0.5 truncate text-xs text-gray-500">
                        {item.description}
                      </p>
                    )}
                  </td>
                  <td className="px-6 py-4">
                    <span className={statusColor(item.status)}>
                      {item.status.replace('_', ' ')}
                    </span>
                  </td>
                  <td className="px-6 py-4">
                    <span className={`text-sm ${priorityColor(item.priority)}`}>
                      {item.priority}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-500">
                    {item.assignee_name || 'Unassigned'}
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-500">
                    {item.due_date
                      ? new Date(item.due_date).toLocaleDateString()
                      : '--'}
                  </td>
                  <td className="px-6 py-4">
                    <div className="relative">
                      <select
                        className="input w-32 text-xs"
                        value={item.status}
                        onChange={(e) =>
                          updateMutation.mutate({
                            id: item.id,
                            status: e.target.value as ActionItemStatus,
                          })
                        }
                      >
                        <option value="pending">Pending</option>
                        <option value="in_progress">In Progress</option>
                        <option value="completed">Completed</option>
                        <option value="cancelled">Cancelled</option>
                      </select>
                    </div>
                  </td>
                </tr>
              ))}
              {data?.items.length === 0 && (
                <tr>
                  <td
                    colSpan={6}
                    className="px-6 py-12 text-center text-gray-500"
                  >
                    No action items found
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
