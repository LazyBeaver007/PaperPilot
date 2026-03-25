import { useEffect, useState } from "react";
import type { Paper, PaperFilters } from "../../lib/api";
import { fetchPapers } from "../../lib/api";
import { PaperCard } from "./PaperCard";

interface PaperListProps {
  filters?: PaperFilters;
  onSelectPaper?: (paper: Paper) => void;
}

export function PaperList({ filters, onSelectPaper }: PaperListProps) {
  const [papers, setPapers] = useState<Paper[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        const data = await fetchPapers(filters);
        setPapers(data);
      } catch (e) {
        setError("Failed to load papers");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [filters]);

  if (loading) {
    return <p className="text-sm text-slate-400">Loading library...</p>;
  }

  if (error) {
    return <p className="text-sm text-red-400">{error}</p>;
  }

  if (!papers.length) {
    return <p className="text-sm text-slate-400">No papers yet. Harvest to begin.</p>;
  }

  return (
    <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-3">
      {papers.map((p) => (
        <PaperCard key={p.id} paper={p} onSelect={onSelectPaper} />
      ))}
    </div>
  );
}
