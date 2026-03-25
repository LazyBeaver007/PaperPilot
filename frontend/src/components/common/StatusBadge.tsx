import { Badge } from "../ui/badge";
import type { PaperStatus } from "../../lib/api";

export function StatusBadge({ status }: { status: PaperStatus }) {
  const label =
    status === "new" ? "New" : status === "indexed" ? "Indexed" : "Summarized";
  const colorClasses =
    status === "new"
      ? "border-emerald-500/40 text-emerald-300 bg-emerald-500/10"
      : status === "indexed"
      ? "border-sky-500/40 text-sky-300 bg-sky-500/10"
      : "border-violet-500/40 text-violet-300 bg-violet-500/10";

  return <Badge className={colorClasses}>{label}</Badge>;
}
