import { apiGet } from "@/lib/api";

export default async function EvidencePage() {
  let raw = "";
  try {
    const data = await apiGet<{ claims: { claim_id: string; claim_text: string; proof_tier: string; source_id: string }[] }>(
      "/api/memory/claims",
    );
    raw = JSON.stringify(data, null, 2);
  } catch (e) {
    raw = e instanceof Error ? e.message : "error";
  }

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold text-zinc-900 dark:text-zinc-50">Evidence Log Viewer</h1>
      <p className="text-sm text-zinc-600 dark:text-zinc-400">
        Live claims from `knowledge-graph/claims.json`. Generated evidence logs live under `evidence-logs/generated/`.
      </p>
      <pre className="max-h-[600px] overflow-auto rounded-lg bg-zinc-950 p-4 text-xs text-zinc-100">{raw}</pre>
    </div>
  );
}
