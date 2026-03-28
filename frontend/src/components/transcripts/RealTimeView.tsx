import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, Radio, Wifi, WifiOff } from 'lucide-react';
import { useTranscriptionWebSocket } from '../../hooks/useWebSocket';
import { formatTimestamp } from '../../utils/format';

export default function RealTimeView() {
  const { id } = useParams<{ id: string }>();
  const meetingId = Number(id);

  const { segments, isConnected, error } = useTranscriptionWebSocket({
    meetingId,
    enabled: !!meetingId,
  });

  return (
    <div>
      <Link
        to={`/meetings/${meetingId}`}
        className="mb-4 inline-flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700"
      >
        <ArrowLeft className="h-4 w-4" /> Back to Meeting
      </Link>

      <div className="mb-6 flex items-center justify-between">
        <h1 className="flex items-center gap-3 text-2xl font-bold text-gray-900">
          <Radio className="h-6 w-6 text-red-500" />
          Live Transcription
        </h1>
        <div className="flex items-center gap-2 text-sm">
          {isConnected ? (
            <>
              <Wifi className="h-4 w-4 text-green-500" />
              <span className="text-green-600">Connected</span>
            </>
          ) : (
            <>
              <WifiOff className="h-4 w-4 text-red-500" />
              <span className="text-red-600">Disconnected</span>
            </>
          )}
        </div>
      </div>

      {error && (
        <div className="mb-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">
          {error}
        </div>
      )}

      <div className="card">
        {segments.length === 0 ? (
          <div className="py-16 text-center text-gray-400">
            <Radio className="mx-auto mb-3 h-12 w-12 animate-pulse" />
            <p>Waiting for transcription data...</p>
            <p className="mt-1 text-xs">
              Segments will appear here as the meeting is transcribed
            </p>
          </div>
        ) : (
          <div className="space-y-3">
            {segments.map((seg, i) => (
              <div
                key={i}
                className="animate-fade-in rounded-lg bg-gray-50 p-3"
              >
                <div className="mb-1 flex items-center gap-2 text-xs">
                  <span className="font-medium text-brand-600">
                    {seg.speaker_label}
                  </span>
                  <span className="text-gray-400">
                    {formatTimestamp(seg.start_time)}
                  </span>
                </div>
                <p className="text-sm text-gray-700">{seg.text}</p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
