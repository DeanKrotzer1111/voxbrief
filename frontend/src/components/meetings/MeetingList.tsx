import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Plus, Search, Clock, Users, ListChecks } from 'lucide-react';
import { meetingsApi } from '../../services/meetings';
import { formatDuration, statusColor } from '../../utils/format';
import type { MeetingStatus } from '../../types';

export default function MeetingList() {
  const queryClient = useQueryClient();
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState<MeetingStatus | ''>('');
  const [page, setPage] = useState(1);
  const [showCreate, setShowCreate] = useState(false);
  const [newTitle, setNewTitle] = useState('');

  const { data, isLoading } = useQuery({
    queryKey: ['meetings', page, search, statusFilter],
    queryFn: () =>
      meetingsApi.list({
        page,
        per_page: 20,
        search: search || undefined,
        status_filter: statusFilter || undefined,
      }),
  });

  const createMutation = useMutation({
    mutationFn: (title: string) => meetingsApi.create({ title }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['meetings'] });
      setShowCreate(false);
      setNewTitle('');
    },
  });

  return (
    <div>
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Meetings</h1>
          <p className="text-sm text-gray-500">
            {data?.total ?? 0} meetings total
          </p>
        </div>
        <button
          onClick={() => setShowCreate(true)}
          className="btn-primary gap-2"
        >
          <Plus className="h-4 w-4" /> New Meeting
        </button>
      </div>

      {/* Filters */}
      <div className="mb-6 flex gap-4">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-2.5 h-4 w-4 text-gray-400" />
          <input
            type="text"
            className="input pl-10"
            placeholder="Search meetings..."
            value={search}
            onChange={(e) => {
              setSearch(e.target.value);
              setPage(1);
            }}
          />
        </div>
        <select
          className="input w-48"
          value={statusFilter}
          onChange={(e) => {
            setStatusFilter(e.target.value as MeetingStatus | '');
            setPage(1);
          }}
        >
          <option value="">All statuses</option>
          <option value="completed">Completed</option>
          <option value="processing">Processing</option>
          <option value="failed">Failed</option>
          <option value="uploading">Uploading</option>
        </select>
      </div>

      {/* Create modal */}
      {showCreate && (
        <div className="card mb-6">
          <h3 className="mb-3 font-medium">Create New Meeting</h3>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              createMutation.mutate(newTitle);
            }}
            className="flex gap-3"
          >
            <input
              className="input flex-1"
              placeholder="Meeting title..."
              value={newTitle}
              onChange={(e) => setNewTitle(e.target.value)}
              required
              autoFocus
            />
            <button type="submit" className="btn-primary" disabled={createMutation.isPending}>
              Create
            </button>
            <button
              type="button"
              className="btn-secondary"
              onClick={() => setShowCreate(false)}
            >
              Cancel
            </button>
          </form>
        </div>
      )}

      {/* Meeting list */}
      {isLoading ? (
        <div className="py-12 text-center text-gray-500">Loading meetings...</div>
      ) : data?.items.length === 0 ? (
        <div className="card py-12 text-center">
          <Mic className="mx-auto mb-3 h-12 w-12 text-gray-300" />
          <p className="text-gray-500">No meetings found</p>
          <p className="mt-1 text-sm text-gray-400">
            Create a new meeting to get started
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          {data?.items.map((meeting) => (
            <Link
              key={meeting.id}
              to={`/meetings/${meeting.id}`}
              className="card flex items-center justify-between transition-shadow hover:shadow-md"
            >
              <div className="min-w-0 flex-1">
                <div className="flex items-center gap-3">
                  <h3 className="truncate font-medium text-gray-900">
                    {meeting.title}
                  </h3>
                  <span className={statusColor(meeting.status)}>
                    {meeting.status}
                  </span>
                </div>
                {meeting.description && (
                  <p className="mt-1 truncate text-sm text-gray-500">
                    {meeting.description}
                  </p>
                )}
                <div className="mt-2 flex items-center gap-4 text-xs text-gray-400">
                  <span className="flex items-center gap-1">
                    <Clock className="h-3 w-3" />
                    {formatDuration(meeting.duration_seconds)}
                  </span>
                  <span className="flex items-center gap-1">
                    <Users className="h-3 w-3" />
                    {meeting.speaker_count} speakers
                  </span>
                  <span className="flex items-center gap-1">
                    <ListChecks className="h-3 w-3" />
                    {meeting.action_item_count} actions
                  </span>
                </div>
              </div>
              <span className="ml-4 text-xs text-gray-400">
                {new Date(meeting.created_at).toLocaleDateString()}
              </span>
            </Link>
          ))}
        </div>
      )}

      {/* Pagination */}
      {data && data.pages > 1 && (
        <div className="mt-6 flex items-center justify-center gap-2">
          <button
            className="btn-secondary text-xs"
            disabled={page <= 1}
            onClick={() => setPage(page - 1)}
          >
            Previous
          </button>
          <span className="text-sm text-gray-500">
            Page {page} of {data.pages}
          </span>
          <button
            className="btn-secondary text-xs"
            disabled={page >= data.pages}
            onClick={() => setPage(page + 1)}
          >
            Next
          </button>
        </div>
      )}
    </div>
  );
}

function Mic(props: React.SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} {...props}>
      <path strokeLinecap="round" strokeLinejoin="round" d="M12 18.75a6 6 0 006-6v-1.5m-6 7.5a6 6 0 01-6-6v-1.5m6 7.5v3.75m-3.75 0h7.5M12 15.75a3 3 0 01-3-3V4.5a3 3 0 116 0v8.25a3 3 0 01-3 3z" />
    </svg>
  );
}
