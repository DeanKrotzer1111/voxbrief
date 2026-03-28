import { useQuery } from '@tanstack/react-query';
import {
  LayoutDashboard,
  Mic,
  ListChecks,
  CheckCircle2,
  FileText,
  Clock,
  Users,
  TrendingUp,
} from 'lucide-react';
import api from '../../services/api';
import { formatDuration } from '../../utils/format';
import type { Team, TeamDashboard as TeamDashboardType } from '../../types';

export default function Dashboard() {
  const { data: teams } = useQuery({
    queryKey: ['teams'],
    queryFn: async () => {
      const { data } = await api.get<Team[]>('/teams');
      return data;
    },
  });

  const { data: dashboards } = useQuery({
    queryKey: ['team-dashboards', teams?.map((t) => t.id)],
    queryFn: async () => {
      if (!teams || teams.length === 0) return [];
      const results = await Promise.all(
        teams.map(async (team) => {
          const { data } = await api.get<TeamDashboardType>(
            `/teams/${team.id}/dashboard`,
          );
          return data;
        }),
      );
      return results;
    },
    enabled: !!teams && teams.length > 0,
  });

  // Aggregate stats
  const totalMeetings =
    dashboards?.reduce((sum, d) => sum + d.total_meetings, 0) ?? 0;
  const totalActions =
    dashboards?.reduce((sum, d) => sum + d.total_action_items, 0) ?? 0;
  const completedActions =
    dashboards?.reduce((sum, d) => sum + d.completed_action_items, 0) ?? 0;
  const totalDecisions =
    dashboards?.reduce((sum, d) => sum + d.total_decisions, 0) ?? 0;
  const overallCompletion =
    totalActions > 0 ? Math.round((completedActions / totalActions) * 100) : 0;

  return (
    <div>
      <div className="mb-6">
        <h1 className="flex items-center gap-2 text-2xl font-bold text-gray-900">
          <LayoutDashboard className="h-7 w-7 text-brand-600" />
          Dashboard
        </h1>
        <p className="text-sm text-gray-500">
          Team performance and meeting analytics
        </p>
      </div>

      {/* Global stats */}
      <div className="mb-8 grid grid-cols-2 gap-4 lg:grid-cols-4">
        {[
          {
            label: 'Total Meetings',
            value: totalMeetings,
            icon: Mic,
            color: 'text-brand-600 bg-brand-50',
          },
          {
            label: 'Action Items',
            value: totalActions,
            icon: ListChecks,
            color: 'text-orange-600 bg-orange-50',
          },
          {
            label: 'Completion Rate',
            value: `${overallCompletion}%`,
            icon: TrendingUp,
            color: 'text-green-600 bg-green-50',
          },
          {
            label: 'Decisions Made',
            value: totalDecisions,
            icon: FileText,
            color: 'text-purple-600 bg-purple-50',
          },
        ].map((stat) => (
          <div key={stat.label} className="card">
            <div className="flex items-center gap-3">
              <div className={`rounded-lg p-2 ${stat.color}`}>
                <stat.icon className="h-5 w-5" />
              </div>
              <div>
                <p className="text-2xl font-bold text-gray-900">{stat.value}</p>
                <p className="text-xs text-gray-500">{stat.label}</p>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Team dashboards */}
      <h2 className="mb-4 text-lg font-semibold text-gray-900">
        Team Performance
      </h2>
      {dashboards && dashboards.length > 0 ? (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          {dashboards.map((dashboard) => (
            <div key={dashboard.team_id} className="card">
              <h3 className="mb-4 flex items-center gap-2 text-lg font-semibold">
                <Users className="h-5 w-5 text-brand-600" />
                {dashboard.team_name}
              </h3>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-xs text-gray-500">Meetings</p>
                  <p className="text-xl font-bold">
                    {dashboard.total_meetings}
                  </p>
                </div>
                <div>
                  <p className="text-xs text-gray-500">Avg Duration</p>
                  <p className="text-xl font-bold">
                    {dashboard.average_meeting_duration
                      ? formatDuration(
                          Math.round(dashboard.average_meeting_duration),
                        )
                      : '--'}
                  </p>
                </div>
                <div>
                  <p className="text-xs text-gray-500">Action Items</p>
                  <p className="text-xl font-bold">
                    {dashboard.completed_action_items}/{dashboard.total_action_items}
                  </p>
                </div>
                <div>
                  <p className="text-xs text-gray-500">Completion Rate</p>
                  <div className="flex items-center gap-2">
                    <p className="text-xl font-bold">
                      {dashboard.completion_rate}%
                    </p>
                    <div className="h-2 flex-1 overflow-hidden rounded-full bg-gray-100">
                      <div
                        className="h-full rounded-full bg-green-500"
                        style={{
                          width: `${Math.min(dashboard.completion_rate, 100)}%`,
                        }}
                      />
                    </div>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="card py-12 text-center text-gray-400">
          <Users className="mx-auto mb-3 h-12 w-12" />
          <p>No teams found</p>
          <p className="mt-1 text-sm">
            Create a team to see performance metrics
          </p>
        </div>
      )}
    </div>
  );
}
