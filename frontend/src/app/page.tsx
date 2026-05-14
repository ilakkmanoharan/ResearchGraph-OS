import { apiGet } from "@/lib/api";

type Health = { status: string; memory_root: string };

export default async function DashboardPage() {
  let health: Health | null = null;
  let err: string | null = null;
  try {
    health = await apiGet<Health>("/api/health");
  } catch (e) {
    err = e instanceof Error ? e.message : "Backend unreachable";
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-zinc-900 dark:text-zinc-50">Dashboard</h1>
        <p className="mt-1 text-sm text-zinc-600 dark:text-zinc-400">
          Ingest sources into the memory tree, search with TF–IDF retrieval, and generate cited briefs.
        </p>
      </div>

      {health ? (
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-900 dark:border-emerald-900 dark:bg-emerald-950/40 dark:text-emerald-100">
          <p className="font-medium">API {health.status}</p>
          <p className="mt-1 font-mono text-xs opacity-90">{health.memory_root}</p>
        </div>
      ) : (
        <div className="rounded-lg border border-amber-200 bg-amber-50 p-4 text-sm text-amber-950 dark:border-amber-900 dark:bg-amber-950/30 dark:text-amber-100">
          <p className="font-medium">Backend not available</p>
          <p className="mt-1">{err}</p>
          <p className="mt-2 text-xs">
            Start the API from <code className="rounded bg-black/5 px-1 py-0.5 dark:bg-white/10">backend/</code>:{" "}
            <code className="rounded bg-black/5 px-1 py-0.5 dark:bg-white/10">uvicorn researchgraph.api.main:app --reload --port 8000</code>
          </p>
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-2">
        {[
          { href: "/ingest", t: "Ingest Source", d: "PDF, URL, note, or YouTube transcript." },
          { href: "/search", t: "Memory Search", d: "Semantic-lite TF–IDF over summaries." },
          { href: "/generate", t: "Generate Document", d: "Markdown + PDF + evidence log." },
          { href: "/seo", t: "SEO Strategy", d: "Topic clusters and keyword seeds from memory." },
        ].map((c) => (
          <a
            key={c.href}
            href={c.href}
            className="rounded-xl border border-zinc-200 bg-white p-4 shadow-sm transition hover:border-zinc-300 dark:border-zinc-800 dark:bg-zinc-900 dark:hover:border-zinc-600"
          >
            <h2 className="font-medium text-zinc-900 dark:text-zinc-50">{c.t}</h2>
            <p className="mt-1 text-sm text-zinc-600 dark:text-zinc-400">{c.d}</p>
          </a>
        ))}
      </div>
    </div>
  );
}
