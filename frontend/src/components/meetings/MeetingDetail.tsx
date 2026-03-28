import { useParams, Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import {
  ArrowLeft,
  Upload,
  Play,
  FileText,
  Download,
  Radio,
} from 'lucide-react';
import { meetingsApi } from '../../services/meetings';
import { formatDuration, statusColor } from '../../utils/format';
import api from '../../services/api';
import type { Transcript, Speaker, ActionItem, Summary } from '../../types';
import SpeakerTimeline from '../transcripts/SpeakerTimeline';
import { useState, useRef } from 'react';

export default function MeetingDetail() {
  const { id } = useParams<{ id: string }>();
  const meetingId = Number(id);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [uploading, setUploading] = useState(false);

  const { data: meeting, refetch } = useQuery({
    queryKey: ['meeting', meetingId],
    queryFn: () => meetingsApi.get(meetingId),
    enabled: !!meetingId,
  });

  const { data: transcript } = useQuery({
    queryKey: ['transcript', meetingId],
    queryFn: async () => {
      const { data } = await api.get<Transcript>(`/transcripts/${meetingId}`);
      return data;
    },
    enabled: meeting?.status === 'completed',
  });

  const { data: speakers } = useQuery({
    queryKey: ['speakers', meetingId],
    queryFn: async () => {
      const { data } = await api.get<Speaker[]>(`/speakers/${meetingId}`);
      return data;
    },
    enabled: meeting?.status === 'completed',
  });

  const handleUpload = async (file: File) => {
    setUploading(true);
    try {
      await meetingsApi.uploadAudio(meetingId, file);
      refetch();
    } finally {
      setUploading(false);
    }
  };

  const handleProcess = async () => {
    await meetingsApi.process(meetingId);
    refetch();
  };

  const handleExport = async (format: 'markdown' | 'pdf') => {
    if (format === 'markdown') {
      const content = await meetingsApi.exportMarkdown(meetingId);
      const blob = new Blob([content], { type: 'text/markdown' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${meeting?.title || 'meeting'}.md`;
      a.click();
    }
  };

  if (!meeting) {
    return <div className="py-12 text-center text-gray-500">Loading...</div>;
  }

  return (
    <div>
      {/* Header */}
      <div className="mb-6">
        <Link
          to="/meetings"
          className="mb-4 inline-flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700"
        >
          <ArrowLeft className="h-4 w-4" /> Back to Meetings
        </Link>
        <div className="flex items-start justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              {meeting.title}
            </h1>
            <div className="mt-2 flex items-center gap-4 text-sm text-gray-500">
              <span className={statusColor(meeting.status)}>
                {meeting.status}
              </span>
              <span>{formatDuration(meeting.duration_seconds)}</span>
              <span>
                {new Date(meeting.created_at).toLocaleDateString()}
              </span>
            </div>
          </div>
          <div className="flex gap-2">
            {meeting.status === 'completed' && (
              <>
                <Link
                  to={`/meetings/${meetingId}/live`}
                  className="btn-secondary gap-2"
                >
                  <Radio className="h-4 w-4" /> Live View
                </Link>
                <button
                  onClick={() => handleExport('markdown')}
                  className="btn-secondary gap-2"
                >
                  <Download className="h-4 w-4" /> Export
                </button>
              </>
            )}
            {meeting.status === 'uploading' && (
              <>
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="audio/*,video/*"
                  className="hidden"
                  onChange={(e) => {
                    const f = e.target.files?.[0];
                    if (f) handleUpload(f);
                  }}
                />
                <button
                  onClick={() => fileInputRef.current?.click()}
                  className="btn-primary gap-2"
                  disabled={uploading}
                >
                  <Upload className="h-4 w-4" />
                  {uploading ? 'Uploading...' : 'Upload Audio'}
                </button>
              </>
            )}
            {meeting.status === 'processing' && (
              <button onClick={handleProcess} className="btn-primary gap-2">
                <Play className="h-4 w-4" /> Process
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Content grid */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Transcript */}
        <div className="lg:col-span-2">
          {transcript ? (
            <div className="card">
              <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold">
                <FileText className="h-5 w-5 text-brand-600" /> Transcript
              </h2>
              <div className="max-h-[600px] space-y-3 overflow-y-auto">
                {transcript.segments.map((seg) => (
                  <div
                    key={seg.id}
                    className="rounded-lg bg-gray-50 p-3"
                  >
                    <div className="mb-1 flex items-center gap-2 text-xs">
                      <span className="font-medium text-brand-600">
                        {seg.speaker_label}
                      </span>
                      <span className="text-gray-400">
                        {Math.floor(seg.start_time / 60)}:
                        {String(Math.floor(seg.start_time % 60)).padStart(2, '0')}
                      </span>
                    </div>
                    <p className="text-sm text-gray-700">{seg.text}</p>
                  </div>
                ))}
              </div>
            </div>
          ) : meeting.status === 'completed' ? (
            <div className="card py-12 text-center text-gray-500">
              Loading transcript...
            </div>
          ) : (
            <div className="card py-12 text-center text-gray-500">
              Transcript will appear here after processing
            </div>
          )}
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* Speaker timeline */}
          {speakers && speakers.length > 0 && (
            <SpeakerTimeline
              speakers={speakers}
              totalDuration={meeting.duration_seconds || 0}
            />
          )}

          {/* Description */}
          {meeting.description && (
            <div className="card">
              <h3 className="mb-2 font-semibold text-gray-900">Description</h3>
              <p className="text-sm text-gray-600">{meeting.description}</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
