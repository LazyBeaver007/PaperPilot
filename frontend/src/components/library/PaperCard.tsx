import { Card, CardDescription, CardTitle } from "../ui/card";
import { StatusBadge } from "../common/StatusBadge";
import type { Paper } from "../../lib/api";

interface PaperCardProps {
  paper: Paper;
  onSelect?: (paper: Paper) => void;
}

export function PaperCard({ paper, onSelect }: PaperCardProps) {
  const { title, authors, year, status, summary } = paper;

  return (
    <button
      onClick={() => onSelect?.(paper)}
      className="w-full text-left"
    >
      <Card className="h-full cursor-pointer border-slate-800 bg-slate-900/60 hover:border-slate-600">
        <div className="flex items-start justify-between gap-2">
          <div className="flex-1">
            <CardTitle className="line-clamp-2 text-sm font-medium text-slate-50">
              {title}
            </CardTitle>
            <CardDescription>
              {authors.join(", ") || "Unknown authors"} · {year || "n/a"}
            </CardDescription>
            {summary && (
              <p className="mt-2 line-clamp-3 text-xs text-slate-300">
                {summary}
              </p>
            )}
          </div>
          <StatusBadge status={status} />
        </div>
      </Card>
    </button>
  );
}
