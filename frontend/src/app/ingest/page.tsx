"use client";

import { useState } from "react";
import { apiBase, apiPost } from "@/lib/api";

export default function IngestPage() {
  const [tab, setTab] = useState<"note" | "url" | "pdf" | "video">("note");
  const [busy, setBusy] = useState(false);
  const [out, setOut] = useState<string>("");

  async function onNote(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setBusy(true);
    setOut("");
    const fd = new FormData(e.currentTarget);
    const title = String(fd.get("title") || "");
    const body = String(fd.get("body") || "");
    try {
      const r = await apiPost<{ result: unknown }>("/api/ingest/note", { title: title || null, body });
      setOut(JSON.stringify(r, null, 2));
    } catch (err) {
      setOut(String(err));
    } finally {
      setBusy(false);
    }
  }

  async function onUrl(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setBusy(true);
    setOut("");
    const fd = new FormData(e.currentTarget);
    const url = String(fd.get("url") || "");
    try {
      const r = await apiPost("/api/ingest/url", { url });
      setOut(JSON.stringify(r, null, 2));
    } catch (err) {
      setOut(String(err));
    } finally {
      setBusy(false);
    }
  }

  async function onPdf(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setBusy(true);
    setOut("");
    const fd = new FormData(e.currentTarget);
    const file = fd.get("file");
    if (!(file instanceof File) || !file.size) {
      setOut("Choose a PDF file.");
      setBusy(false);
      return;
    }
    try {
      const form = new FormData();
      form.append("file", file);
      const res = await fetch(`${apiBase()}/api/ingest/pdf`, {
        method: "POST",
        body: form,
      });
      const r = await res.json();
      if (!res.ok) throw new Error(JSON.stringify(r));
      setOut(JSON.stringify(r, null, 2));
    } catch (err) {
      setOut(String(err));
    } finally {
      setBusy(false);
    }
  }

  async function onVideo(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setBusy(true);
    setOut("");
    const fd = new FormData(e.currentTarget);
    const youtube_url = String(fd.get("youtube_url") || "");
    try {
      const r = await apiPost("/api/ingest/video", { youtube_url, language: "en" });
      setOut(JSON.stringify(r, null, 2));
    } catch (err) {
      setOut(String(err));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-zinc-900 dark:text-zinc-50">Ingest Source</h1>
        <p className="mt-1 text-sm text-zinc-600 dark:text-zinc-400">Material is written under `researchgraph-memory/`.</p>
      </div>

      <div className="flex gap-2">
        {(["note", "url", "pdf", "video"] as const).map((t) => (
          <button
            key={t}
            type="button"
            onClick={() => setTab(t)}
            className={`rounded-md px-3 py-1.5 text-sm font-medium ${
              tab === t
                ? "bg-zinc-900 text-white dark:bg-zinc-100 dark:text-zinc-900"
                : "bg-zinc-100 text-zinc-700 hover:bg-zinc-200 dark:bg-zinc-800 dark:text-zinc-200 dark:hover:bg-zinc-700"
            }`}
          >
            {t.toUpperCase()}
          </button>
        ))}
      </div>

      {tab === "note" && (
        <form onSubmit={onNote} className="space-y-3 rounded-xl border border-zinc-200 bg-white p-4 dark:border-zinc-800 dark:bg-zinc-900">
          <input name="title" placeholder="Title (optional)" className="w-full rounded border border-zinc-300 px-3 py-2 text-sm dark:border-zinc-700 dark:bg-zinc-950" />
          <textarea
            name="body"
            required
            rows={10}
            placeholder="Markdown note…"
            className="w-full rounded border border-zinc-300 px-3 py-2 font-mono text-sm dark:border-zinc-700 dark:bg-zinc-950"
          />
          <button
            disabled={busy}
            className="rounded-md bg-zinc-900 px-4 py-2 text-sm font-medium text-white disabled:opacity-50 dark:bg-zinc-100 dark:text-zinc-900"
          >
            {busy ? "Ingesting…" : "Ingest note"}
          </button>
        </form>
      )}

      {tab === "url" && (
        <form onSubmit={onUrl} className="space-y-3 rounded-xl border border-zinc-200 bg-white p-4 dark:border-zinc-800 dark:bg-zinc-900">
          <input name="url" required type="url" placeholder="https://…" className="w-full rounded border border-zinc-300 px-3 py-2 text-sm dark:border-zinc-700 dark:bg-zinc-950" />
          <button
            disabled={busy}
            className="rounded-md bg-zinc-900 px-4 py-2 text-sm font-medium text-white disabled:opacity-50 dark:bg-zinc-100 dark:text-zinc-900"
          >
            {busy ? "Fetching…" : "Ingest URL"}
          </button>
        </form>
      )}

      {tab === "pdf" && (
        <form onSubmit={onPdf} className="space-y-3 rounded-xl border border-zinc-200 bg-white p-4 dark:border-zinc-800 dark:bg-zinc-900">
          <input name="file" type="file" accept="application/pdf" required className="text-sm" />
          <button
            disabled={busy}
            className="rounded-md bg-zinc-900 px-4 py-2 text-sm font-medium text-white disabled:opacity-50 dark:bg-zinc-100 dark:text-zinc-900"
          >
            {busy ? "Uploading…" : "Ingest PDF"}
          </button>
        </form>
      )}

      {tab === "video" && (
        <form onSubmit={onVideo} className="space-y-3 rounded-xl border border-zinc-200 bg-white p-4 dark:border-zinc-800 dark:bg-zinc-900">
          <input name="youtube_url" required type="url" placeholder="YouTube URL" className="w-full rounded border border-zinc-300 px-3 py-2 text-sm dark:border-zinc-700 dark:bg-zinc-950" />
          <button
            disabled={busy}
            className="rounded-md bg-zinc-900 px-4 py-2 text-sm font-medium text-white disabled:opacity-50 dark:bg-zinc-100 dark:text-zinc-900"
          >
            {busy ? "Fetching transcript…" : "Ingest transcript"}
          </button>
        </form>
      )}

      {out && (
        <pre className="max-h-[480px] overflow-auto rounded-lg bg-zinc-950 p-4 text-xs text-zinc-100">{out}</pre>
      )}
    </div>
  );
}
