import { useState, useEffect } from 'react';
import { API_BASE } from './api';

export function useSSE(channelId: string | null) {
  const [status, setStatus] = useState<string>('idle');
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!channelId) return;

    // Reset state on new channel
    setStatus('connecting');
    setData(null);
    setError(null);

    const eventSource = new EventSource(`${API_BASE}/stream/${channelId}`);

    eventSource.onmessage = (event) => {
      try {
        const parsed = JSON.parse(event.data);
        setStatus(parsed.status);
        setData(parsed);

        // Auto close if we hit a terminal state
        if (['done', 'error', 'failed', 'refresh_complete'].includes(parsed.status)) {
          eventSource.close();
        }
      } catch (err) {
        console.error("Failed to parse SSE message", err);
      }
    };

    eventSource.onerror = (err) => {
      console.error("SSE Error:", err);
      setError("Connection to status stream lost.");
      eventSource.close();
      setStatus('error');
    };

    return () => {
      eventSource.close();
    };
  }, [channelId]);

  return { status, data, error };
}
