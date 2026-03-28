/** Shared TypeScript types for VoxBrief frontend. */

export type MeetingStatus =
  | 'uploading'
  | 'processing'
  | 'transcribing'
  | 'summarizing'
  | 'completed'
  | 'failed';

export type ActionItemStatus = 'pending' | 'in_progress' | 'completed' | 'cancelled';
export type ActionItemPriority = 'low' | 'medium' | 'high' | 'critical';

export interface User {
  id: number;
  email: string;
  full_name: string;
  is_active: boolean;
  is_admin: boolean;
  avatar_url: string | null;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Meeting {
  id: number;
  title: string;
  description: string | null;
  status: MeetingStatus;
  audio_file_path: string | null;
  duration_seconds: number | null;
  scheduled_start: string | null;
  scheduled_end: string | null;
  owner_id: number;
  team_id: number | null;
  created_at: string;
  updated_at: string;
}

export interface MeetingListItem {
  id: number;
  title: string;
  description: string | null;
  status: MeetingStatus;
  duration_seconds: number | null;
  owner_id: number;
  team_id: number | null;
  created_at: string;
  speaker_count: number;
  action_item_count: number;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  per_page: number;
  pages: number;
}

export interface TranscriptSegment {
  id: number;
  speaker_label: string;
  speaker_id: number | null;
  text: string;
  start_time: number;
  end_time: number;
  confidence: number;
  segment_index: number;
}

export interface Transcript {
  id: number;
  meeting_id: number;
  full_text: string;
  language: string;
  model_used: string;
  segments: TranscriptSegment[];
  created_at: string;
}

export interface ActionItem {
  id: number;
  meeting_id: number;
  title: string;
  description: string | null;
  status: ActionItemStatus;
  priority: ActionItemPriority;
  assignee_id: number | null;
  assignee_name: string | null;
  due_date: string | null;
  source_text: string | null;
  source_timestamp: number | null;
  created_at: string;
  completed_at: string | null;
}

export interface Speaker {
  id: number;
  meeting_id: number;
  label: string;
  identified_name: string | null;
  user_id: number | null;
  talk_time_seconds: number;
  segment_count: number;
}

export interface Summary {
  id: number;
  meeting_id: number;
  executive_summary: string;
  key_points: string;
  topics_discussed: string;
  sentiment: string | null;
  model_used: string;
  created_at: string;
}

export interface Decision {
  id: number;
  meeting_id: number;
  title: string;
  description: string;
  decided_by: string | null;
  category: string | null;
  source_text: string | null;
  source_timestamp: number | null;
  created_at: string;
}

export interface SearchResult {
  meeting_id: number;
  meeting_title: string;
  segment_text: string;
  speaker_label: string;
  start_time: number;
  end_time: number;
  relevance_score: number;
}

export interface SearchResponse {
  query: string;
  results: SearchResult[];
  total: number;
}

export interface Team {
  id: number;
  name: string;
  description: string | null;
  members: User[];
  created_at: string;
}

export interface TeamDashboard {
  team_id: number;
  team_name: string;
  total_meetings: number;
  total_action_items: number;
  completed_action_items: number;
  completion_rate: number;
  total_decisions: number;
  average_meeting_duration: number | null;
}
