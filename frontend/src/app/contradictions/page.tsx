import { apiGet } from "@/lib/api";

export default async function ContradictionsPage() {
  let raw = "";
  try {
    const data = await apiGet("/api/memory/contradictions");
    raw = JSON.stringify(data, null, 2);
  } catch (e) {
    raw = e instanceof Error ? e.message : "error";
  }

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold text-zinc-900 dark:text-zinc-50">Contradictions</h1>
      <p className="text-sm text-zinc-600 dark:text-zinc-400">Entries from `knowledge-graph/contradictions.json` (heuristic detector).</p>
      <pre className="max-h-[600px] overflow-auto rounded-lg bg-zinc-950 p-4 text-xs text-zinc-100">{raw}</pre>
    </div>
  );
}
