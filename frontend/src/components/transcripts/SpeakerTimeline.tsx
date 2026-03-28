import type { Speaker } from '../../types';
import { formatDuration } from '../../utils/format';

const SPEAKER_COLORS = [
  'bg-blue-500',
  'bg-green-500',
  'bg-purple-500',
  'bg-orange-500',
  'bg-pink-500',
  'bg-teal-500',
  'bg-indigo-500',
  'bg-red-500',
];

interface Props {
  speakers: Speaker[];
  totalDuration: number;
}

export default function SpeakerTimeline({ speakers, totalDuration }: Props) {
  const sortedSpeakers = [...speakers].sort(
    (a, b) => b.talk_time_seconds - a.talk_time_seconds,
  );

  return (
    <div className="card">
      <h3 className="mb-4 font-semibold text-gray-900">Speakers</h3>
      <div className="space-y-4">
        {sortedSpeakers.map((speaker, i) => {
          const pct =
            totalDuration > 0
              ? (speaker.talk_time_seconds / totalDuration) * 100
              : 0;
          return (
            <div key={speaker.id}>
              <div className="mb-1 flex items-center justify-between text-sm">
                <span className="font-medium text-gray-700">
                  {speaker.identified_name || speaker.label}
                </span>
                <span className="text-xs text-gray-400">
                  {formatDuration(speaker.talk_time_seconds)} ({Math.round(pct)}%)
                </span>
              </div>
              <div className="h-2 overflow-hidden rounded-full bg-gray-100">
                <div
                  className={`h-full rounded-full ${SPEAKER_COLORS[i % SPEAKER_COLORS.length]}`}
                  style={{ width: `${Math.min(pct, 100)}%` }}
                />
              </div>
              <p className="mt-0.5 text-xs text-gray-400">
                {speaker.segment_count} segments
              </p>
            </div>
          );
        })}
      </div>
    </div>
  );
}
