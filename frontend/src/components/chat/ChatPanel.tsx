import { useState } from "react";
import { MessageCircle, Send } from "lucide-react";
import { Button } from "../ui/button";
import { Input } from "../ui/input";
import { streamChat, type ChatEvent } from "../../lib/chatStream";
import type { Paper } from "../../lib/api";

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  sources?: string[];
}

interface ChatPanelProps {
  selectedPaper?: Paper | null;
}

export function ChatPanel({ selectedPaper }: ChatPanelProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [isStreaming, setIsStreaming] = useState(false);

  async function handleSend() {
    const query = input.trim();
    if (!query || isStreaming) return;

    const finalQuery = selectedPaper
      ? `${query}\n\n(Focus on paper: ${selectedPaper.title} [${selectedPaper.id}])`
      : query;

    // Add the user message and a placeholder assistant message we will update
    setMessages((prev) => [...prev, { role: "user", content: query }, { role: "assistant", content: "" }]);
    setInput("");
    setIsStreaming(true);

    let assistantContent = "";
    let sources: string[] | undefined;

    try {
      for await (const evt of streamChat(finalQuery)) {
        if (evt.type === "token") {
          assistantContent += evt.content;
          setMessages((prev) => {
            if (!prev.length) return prev;
            const updated = [...prev];
            const lastIndex = updated.length - 1;
            const last = updated[lastIndex];
            if (last.role === "assistant") {
              updated[lastIndex] = { ...last, content: assistantContent };
            }
            return updated;
          });
        } else if (evt.type === "done") {
          sources = evt.sources;
        } else if (evt.type === "error") {
          setMessages((prev) => [
            ...prev,
            { role: "assistant", content: `Error: ${evt.error}` },
          ]);
        }
      }
    } finally {
      setIsStreaming(false);
      if (sources && assistantContent) {
        setMessages((prev) => {
          if (!prev.length) return prev;
          const updated = [...prev];
          const lastIndex = updated.length - 1;
          const last = updated[lastIndex];
          if (last.role === "assistant") {
            updated[lastIndex] = { ...last, sources };
          }
          return updated;
        });
      }
    }
  }

  return (
    <section className="flex h-full min-h-0 flex-col rounded-xl border border-slate-800 bg-slate-950/60 p-4">
      <header className="mb-2 shrink-0 flex flex-col gap-1 text-sm text-slate-200">
        <div className="flex items-center gap-2">
          <MessageCircle className="h-4 w-4 text-emerald-400" />
          <span>Research Assistant</span>
        </div>
        {selectedPaper && (
          <div className="text-xs text-slate-400">
            <div className="font-medium text-slate-100">{selectedPaper.title}</div>
            <div className="text-[11px] text-slate-400">
              {selectedPaper.authors.join(", ") || "Unknown authors"} · {selectedPaper.year || "n/a"}
            </div>
            {selectedPaper.summary && (
              <p className="mt-1 line-clamp-4 text-[11px] text-slate-300">
                {selectedPaper.summary}
              </p>
            )}
          </div>
        )}
      </header>

      <div className="min-h-0 flex-1 space-y-3 overflow-y-auto rounded-md bg-slate-950/60 p-3 text-sm">
        {messages.length === 0 && (
          <p className="text-slate-500">
            {selectedPaper
              ? "Ask a question about this paper or the broader library. I will answer using your local Llama 3.2 model and show which papers were used."
              : "Ask about your indexed papers. I will answer using your local Llama 3.2 model and show which papers were used."}
          </p>
        )}
        {messages.map((m, idx) => (
          <div key={idx} className="space-y-1">
            <div
              className={
                m.role === "user"
                  ? "text-sky-300"
                  : "whitespace-pre-wrap text-slate-100"
              }
            >
              <span className="mr-1 text-xs uppercase text-slate-500">
                {m.role === "user" ? "You" : "Assistant"}:
              </span>
              {m.content}
            </div>
            {m.sources && m.sources.length > 0 && (
              <div className="flex flex-wrap gap-1 text-[11px] text-slate-400">
                <span className="mr-1 text-slate-500">Sources:</span>
                {m.sources.map((s) => (
                  <span
                    key={s}
                    className="rounded-full border border-slate-700 bg-slate-900 px-2 py-0.5 text-[11px]"
                  >
                    {s}
                  </span>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>

      <form
        className="mt-3 shrink-0 flex gap-2"
        onSubmit={(e) => {
          e.preventDefault();
          handleSend();
        }}
      >
        <Input
          placeholder="Ask about federated learning, continual learning, ..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
        />
        <Button type="submit" disabled={isStreaming || !input.trim()} className="gap-1">
          <Send className="h-4 w-4" />
          Ask
        </Button>
      </form>
    </section>
  );
}
