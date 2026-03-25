import { useState } from "react";
import { PaperList } from "../components/library/PaperList";
import { ChatPanel } from "../components/chat/ChatPanel";
import type { PaperFilters, Paper } from "../lib/api";

interface LibraryPageProps {
  filters?: PaperFilters;
}

export function LibraryPage({ filters }: LibraryPageProps) {
  const [selectedPaper, setSelectedPaper] = useState<Paper | null>(null);

  return (
    <main className="flex h-screen flex-1 flex-col bg-slate-950/80 p-4">
      <div className="mb-3 flex items-center justify-between">
        <div>
          <h1 className="text-lg font-semibold text-slate-50">Library</h1>
          <p className="text-xs text-slate-400">
            Browse harvested papers and chat with the PaperPilot assistant.
          </p>
        </div>
      </div>

      <div className="grid min-h-0 flex-1 gap-4 md:grid-cols-5">
        <div className="md:col-span-3 overflow-y-auto pr-1">
          <PaperList
            filters={filters}
            onSelectPaper={(p) => setSelectedPaper(p)}
          />
        </div>
        <div className="min-h-0 md:col-span-2 h-full">
          <ChatPanel selectedPaper={selectedPaper} />
        </div>
      </div>
    </main>
  );
}
