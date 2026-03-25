export type PaperStatus = "new" | "indexed" | "summarized";

export interface Paper {
  id: string;
  title: string;
  authors: string[];
  year?: number;
  status: PaperStatus;
  summary?: string;
}

export interface PaperFilters {
  query?: string;
  year?: string;
}

export interface Job {
  id: string;
  type: string;
  status: "pending" | "running" | "completed" | "failed";
  message?: string;
}

const API_BASE = "http://localhost:8000/api";

export async function fetchPapers(filters?: PaperFilters): Promise<Paper[]> {
  const url = new URL(`${API_BASE}/papers`);

  if (filters?.query && filters.query.trim()) {
    url.searchParams.set("q", filters.query.trim());
  }

  if (filters?.year && filters.year.trim()) {
    const year = Number(filters.year);
    if (Number.isFinite(year)) {
      url.searchParams.set("year", String(year));
    }
  }

  const res = await fetch(url.toString());
  if (!res.ok) throw new Error("Failed to fetch papers");
  const data = await res.json();
  return data.papers ?? [];
}

export async function startCrawl(filters?: PaperFilters): Promise<Job> {
  const body: Record<string, unknown> = {};

  if (filters?.year && filters.year.trim()) {
    const year = Number(filters.year);
    if (Number.isFinite(year)) {
      body.year = year;
    }
  }

  const res = await fetch(`${API_BASE}/jobs/crawl`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: Object.keys(body).length ? JSON.stringify(body) : undefined,
  });
  if (!res.ok) throw new Error("Failed to start crawl job");
  return res.json();
}

export async function startIndex(): Promise<Job> {
  const res = await fetch(`${API_BASE}/jobs/index`, { method: "POST" });
  if (!res.ok) throw new Error("Failed to start index job");
  return res.json();
}

export async function getJob(jobId: string): Promise<Job> {
  const res = await fetch(`${API_BASE}/jobs/${jobId}`);
  if (!res.ok) throw new Error("Failed to fetch job status");
  return res.json();
}
