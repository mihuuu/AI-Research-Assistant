const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function startResearch(topic: string): Promise<{ session_id: string }> {
  const res = await fetch(`${API_BASE}/api/research`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ topic }),
  });
  if (!res.ok) throw new Error(`Failed to start research: ${res.statusText}`);
  return res.json();
}

export async function getResearchSession(sessionId: string) {
  const res = await fetch(`${API_BASE}/api/research/${sessionId}`);
  if (!res.ok) throw new Error(`Failed to fetch session: ${res.statusText}`);
  return res.json();
}

export async function listResearchSessions() {
  const res = await fetch(`${API_BASE}/api/research`);
  if (!res.ok) throw new Error(`Failed to list sessions: ${res.statusText}`);
  return res.json();
}

export function subscribeToResearch(
  sessionId: string,
  onEvent: (event: string, data: Record<string, unknown>) => void,
  onDone: () => void,
): EventSource {
  const es = new EventSource(`${API_BASE}/api/research/${sessionId}/stream`);

  const events = ["status", "papers", "summaries", "error", "done"];
  for (const eventName of events) {
    es.addEventListener(eventName, (e: MessageEvent) => {
      const data = JSON.parse(e.data);
      if (eventName === "done") {
        es.close();
        onDone();
      } else {
        onEvent(eventName, data);
      }
    });
  }

  es.onerror = () => {
    es.close();
    onDone();
  };

  return es;
}
