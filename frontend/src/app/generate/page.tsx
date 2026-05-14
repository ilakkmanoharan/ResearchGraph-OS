"use client";

import { useState } from "react";
import { apiPost } from "@/lib/api";

const defaultBody = {
  topic: "Nature Foundation Models for Biotech Founders",
  title: "Nature Foundation Models: AI Infrastructure for Programmable Biology",
  audience: "biotech founders and frontier AI investors",
  output_formats: ["markdown", "pdf"],
  include_seo_analysis: true,
  include_evidence_log: true,
  include_contradiction_check: true,
  save_to_github: false,
  depth: "advanced",
  tone: "technical but investor-readable",
};

export default function GeneratePage() {
  const [json, setJson] = useState(JSON.stringify(defaultBody, null, 2));
  const [busy, setBusy] = useState(false);
  const [out, setOut] = useState<string>("");

  async function run(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setOut("");
    try {
      const body = JSON.parse(json);
      const r = await apiPost("/api/generate/document", body);
      setOut(JSON.stringify(r, null, 2));
    } catch (err) {
      setOut(String(err));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold text-zinc-900 dark:text-zinc-50">Generate Document</h1>
      <p className="text-sm text-zinc-600 dark:text-zinc-400">POST body matches the spec example; toggle `save_to_github` after `git init` in the memory folder.</p>
      <form onSubmit={run} className="space-y-3">
        <textarea
          value={json}
          onChange={(e) => setJson(e.target.value)}
          rows={18}
          className="w-full rounded border border-zinc-300 p-3 font-mono text-xs dark:border-zinc-700 dark:bg-zinc-900"
        />
        <button
          disabled={busy}
          className="rounded-md bg-zinc-900 px-4 py-2 text-sm font-medium text-white disabled:opacity-50 dark:bg-zinc-100 dark:text-zinc-900"
        >
          {busy ? "Generating…" : "Generate"}
        </button>
      </form>
      {out && <pre className="max-h-[520px] overflow-auto rounded-lg bg-zinc-950 p-4 text-xs text-zinc-100">{out}</pre>}
    </div>
  );
}
