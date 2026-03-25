export type ChatEvent =
  | { type: "token"; content: string }
  | { type: "done"; sources: string[] }
  | { type: "error"; error: string };

const API_BASE = "http://localhost:8000/api";

export async function* streamChat(query: string): AsyncGenerator<ChatEvent, void, unknown> {
  const res = await fetch(`${API_BASE}/chat/stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query }),
  });

  if (!res.ok || !res.body) {
    yield { type: "error", error: "Failed to start chat stream" };
    return;
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder("utf-8");
  let buffer = "";

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });

    const parts = buffer.split("\n\n");
    buffer = parts.pop() ?? "";

    for (const part of parts) {
      const line = part.trim();
      if (!line.startsWith("data:")) continue;
      const jsonStr = line.slice("data:".length).trim();
      try {
        const evt = JSON.parse(jsonStr) as ChatEvent;
        yield evt;
      } catch {
        // ignore malformed chunk
      }
    }
  }

  if (buffer.trim().startsWith("data:")) {
    try {
      const evt = JSON.parse(buffer.trim().slice("data:".length).trim()) as ChatEvent;
      yield evt;
    } catch {
      // ignore
    }
  }
}
