/** WebSocket hook for real-time transcription streaming. */

import { useCallback, useEffect, useRef, useState } from 'react';
import type { TranscriptSegment } from '../types';

const WS_BASE = import.meta.env.VITE_WS_URL || `ws://${window.location.host}`;

interface UseWebSocketOptions {
  meetingId: number;
  enabled?: boolean;
}

interface UseWebSocketReturn {
  segments: TranscriptSegment[];
  isConnected: boolean;
  error: string | null;
}

export function useTranscriptionWebSocket({
  meetingId,
  enabled = true,
}: UseWebSocketOptions): UseWebSocketReturn {
  const [segments, setSegments] = useState<TranscriptSegment[]>([]);
  const [isConnected, setIsConnected] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimer = useRef<ReturnType<typeof setTimeout>>();

  const connect = useCallback(() => {
    if (!enabled) return;

    const token = localStorage.getItem('voxbrief_token');
    if (!token) {
      setError('Authentication required');
      return;
    }

    const ws = new WebSocket(
      `${WS_BASE}/ws/transcription/${meetingId}?token=${token}`,
    );

    ws.onopen = () => {
      setIsConnected(true);
      setError(null);
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.type === 'segment' && data.segment) {
          setSegments((prev) => [...prev, data.segment]);
        }
      } catch {
        // Ignore non-JSON messages
      }
    };

    ws.onerror = () => {
      setError('WebSocket connection error');
    };

    ws.onclose = () => {
      setIsConnected(false);
      // Attempt reconnect after 3 seconds
      reconnectTimer.current = setTimeout(connect, 3000);
    };

    wsRef.current = ws;
  }, [meetingId, enabled]);

  useEffect(() => {
    connect();
    return () => {
      if (reconnectTimer.current) clearTimeout(reconnectTimer.current);
      wsRef.current?.close();
    };
  }, [connect]);

  return { segments, isConnected, error };
}
