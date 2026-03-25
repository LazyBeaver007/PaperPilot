import { useState } from "react";
import { LibraryBig, PlayCircle, Database, CalendarRange } from "lucide-react";
import { Button } from "../ui/button";
import { Input } from "../ui/input";
import { startCrawl, startIndex, type Job } from "../../lib/api";

interface SidebarProps {
  filters: {
    query: string;
    year: string;
  };
  onFiltersChange: (filters: SidebarProps["filters"]) => void;
}

export function Sidebar({ filters, onFiltersChange }: SidebarProps) {
  const { query, year } = filters;
  const [jobMessage, setJobMessage] = useState<string | null>(null);

  function updateFilters(patch: Partial<SidebarProps["filters"]>) {
    onFiltersChange({ ...filters, ...patch });
  }

  async function handleCrawl() {
    try {
      setJobMessage("Starting harvest...");
      const job: Job = await startCrawl(filters);
      setJobMessage(`Harvest job started: ${job.id}`);
    } catch (e) {
      setJobMessage("Failed to start harvest.");
    }
  }

  async function handleIndex() {
    try {
      setJobMessage("Starting index...");
      const job: Job = await startIndex();
      setJobMessage(`Index job started: ${job.id}`);
    } catch (e) {
      setJobMessage("Failed to start index.");
    }
  }

  return (
    <aside className="flex h-screen w-80 flex-col border-r border-slate-800 bg-slate-950/80 px-4 py-6">
      <div className="mb-6 flex items-center gap-2 text-slate-50">
        <LibraryBig className="h-6 w-6 text-emerald-400" />
        <div>
          <div className="text-sm font-semibold">PaperPilot</div>
          <div className="text-xs text-slate-400">Your AI paper copilot</div>
        </div>
      </div>

      <div className="space-y-4 text-xs">
        <div className="space-y-2">
          <div className="flex items-center gap-2 text-slate-300">
            <CalendarRange className="h-4 w-4" />
            <span>Year</span>
          </div>
          <Input
            type="number"
            min={1991}
            max={new Date().getFullYear()}
            placeholder="2025"
            value={year}
            onChange={(e) => updateFilters({ year: e.target.value })}
          />
        </div>

        <div className="space-y-2">
          <div className="text-slate-300">Search query</div>
          <Input
            placeholder="Federated learning, continual..."
            value={query}
            onChange={(e) => updateFilters({ query: e.target.value })}
          />
        </div>

        <div className="space-y-2 pt-2">
          <div className="text-slate-300">Pipelines</div>
          <div className="flex flex-col gap-2">
            <Button onClick={handleCrawl} className="justify-start gap-2">
              <PlayCircle className="h-4 w-4 text-emerald-400" /> Harvest (Crawler)
            </Button>
            <Button onClick={handleIndex} className="justify-start gap-2">
              <Database className="h-4 w-4 text-sky-400" /> Index (Ingestor)
            </Button>
          </div>
          {jobMessage && <p className="pt-1 text-[11px] text-slate-400">{jobMessage}</p>}
        </div>
      </div>

      <div className="mt-auto text-[11px] text-slate-500">
        <p>Backend: FastAPI · Llama 3.2 · Chroma</p>
      </div>
    </aside>
  );
}
