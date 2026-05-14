"use client";

import { useState } from "react";
import { apiPost } from "@/lib/api";

export default function SeoPage() {
  const [topic, setTopic] = useState("Nature Foundation Models for Biotech Founders");
  const [busy, setBusy] = useState(false);
  const [out, setOut] = useState<string>("");

  async function run(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setOut("");
    try {
      const r = await apiPost("/api/seo/analyze", {
        topic,
        title: topic,
        audience: "operators",
        output_formats: ["markdown"],
        include_seo_analysis: true,
        include_evidence_log: false,
        include_contradiction_check: false,
        save_to_github: false,
        depth: "standard",
        tone: "concise",
      });
      setOut(JSON.stringify(r, null, 2));
    } catch (err) {
      setOut(String(err));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold text-zinc-900 dark:text-zinc-50">SEO Strategy</h1>
      <form onSubmit={run} className="flex flex-col gap-3 sm:flex-row">
        <input
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
          className="flex-1 rounded border border-zinc-300 px-3 py-2 text-sm dark:border-zinc-700 dark:bg-zinc-900"
        />
        <button
          disabled={busy}
          className="rounded-md bg-zinc-900 px-4 py-2 text-sm font-medium text-white disabled:opacity-50 dark:bg-zinc-100 dark:text-zinc-900"
        >
          {busy ? "Analyzing…" : "Analyze"}
        </button>
      </form>
      {out && <pre className="max-h-[520px] overflow-auto rounded-lg bg-zinc-950 p-4 text-xs text-zinc-100">{out}</pre>}
    </div>
  );
}
