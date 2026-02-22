import { useEffect, useRef, useCallback } from "react";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export function useEventSource(onTweet) {
  const esRef = useRef(null);
  const onTweetRef = useRef(onTweet);
  onTweetRef.current = onTweet;

  const connect = useCallback(() => {
    if (esRef.current) {
      esRef.current.close();
    }

    const es = new EventSource(`${API_URL}/api/stream`);
    esRef.current = es;

    es.addEventListener("tweet", (e) => {
      try {
        const tweet = JSON.parse(e.data);
        onTweetRef.current(tweet);
      } catch {
        // ignore parse errors
      }
    });

    es.onerror = () => {
      es.close();
      // Reconnect after 5 seconds
      setTimeout(connect, 5000);
    };

    return es;
  }, []);

  useEffect(() => {
    const es = connect();
    return () => es.close();
  }, [connect]);
}
