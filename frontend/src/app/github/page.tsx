"use client";

import { useState } from "react";
import { apiPost } from "@/lib/api";

export default function GitHubPage() {
  const [message, setMessage] = useState("chore: sync memory from ResearchGraph OS UI");
  const [busy, setBusy] = useState(false);
  const [out, setOut] = useState<string>("");

  async function run(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setOut("");
    try {
      const r = await apiPost<{ returncode: number; output: string }>("/api/github/commit", { message });
      setOut(JSON.stringify(r, null, 2));
    } catch (err) {
      setOut(String(err));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold text-zinc-900 dark:text-zinc-50">GitHub Memory</h1>
      <p className="text-sm text-zinc-600 dark:text-zinc-400">
        Local MVP runs <code className="rounded bg-zinc-100 px-1 py-0.5 font-mono text-xs dark:bg-zinc-800">git commit</code> inside
        `researchgraph-memory/`. Add a GitHub remote manually when you are ready to push.
      </p>
      <form onSubmit={run} className="space-y-3 rounded-xl border border-zinc-200 bg-white p-4 dark:border-zinc-800 dark:bg-zinc-900">
        <input
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          className="w-full rounded border border-zinc-300 px-3 py-2 text-sm dark:border-zinc-700 dark:bg-zinc-950"
        />
        <button
          disabled={busy}
          className="rounded-md bg-zinc-900 px-4 py-2 text-sm font-medium text-white disabled:opacity-50 dark:bg-zinc-100 dark:text-zinc-900"
        >
          {busy ? "Committing…" : "Commit all changes"}
        </button>
      </form>
      {out && <pre className="max-h-[360px] overflow-auto rounded-lg bg-zinc-950 p-4 text-xs text-zinc-100">{out}</pre>}
    </div>
  );
}
