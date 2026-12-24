"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { API, bar, label, money, tone } from "./ui";

type Summary = {
  total: number;
  high: number;
  medium: number;
  high_by_category: Record<string, number>;
};

type Tx = {
  id: number;
  time: string;
  amt: number;
  category: string;
  score: number;
  action: string;
};

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${API}${path}`);
  if (!res.ok) throw new Error(`Request failed: ${res.status}`);
  return res.json();
}

export default function Home() {
  const [summary, setSummary] = useState<Summary | null>(null);
  const [level, setLevel] = useState("High");
  const [rows, setRows] = useState<Tx[]>([]);
  const [error, setError] = useState("");
  const router = useRouter();

  useEffect(() => {
    get<Summary>("/summary").then(setSummary).catch((e) => setError(e.message));
  }, []);

  useEffect(() => {
    let current = true; // ignore a slow reply for a level no longer selected
    get<Tx[]>(`/transactions?level=${level}`)
      .then((data) => current && setRows(data))
      .catch((e) => current && setError(e.message));
    return () => {
      current = false;
    };
  }, [level]);

  const counts: Record<string, number | undefined> = {
    High: summary?.high,
    Medium: summary?.medium,
    Low: summary ? summary.total - summary.high - summary.medium : undefined,
  };
  const categories = Object.entries(summary?.high_by_category ?? {});
  const max = Math.max(1, ...categories.map(([, n]) => n));

  return (
    <main className="min-h-screen bg-slate-100 text-slate-900">
      <header className="bg-slate-900 text-white">
        <div className="mx-auto max-w-6xl px-6 py-6">
          <h1 className="text-2xl font-semibold tracking-tight">VEYRITH</h1>
          <p className="text-sm text-slate-300">
            Fraud alerts on {summary?.total.toLocaleString() ?? "…"} simulated transactions. This sample has more fraud than normal (5%).
          </p>
        </div>
      </header>

      <div className="mx-auto max-w-6xl space-y-6 px-6 py-6">
        {error && <p className="rounded-md bg-red-100 p-3 text-red-800">{error}. Check that the API is running.</p>}

        <div className="grid gap-3 sm:grid-cols-3">
          {["High", "Medium", "Low"].map((l) => (
            <button
              key={l}
              onClick={() => setLevel(l)}
              aria-pressed={level === l}
              className={`rounded-lg border-2 bg-white p-4 text-left ${level === l ? "border-slate-900" : "border-transparent hover:border-slate-300"}`}
            >
              <span className={`rounded px-2 py-0.5 text-sm font-medium ${tone[l]}`}>{l} risk</span>
              <span className="mt-2 block text-3xl font-semibold tabular-nums">{counts[l]?.toLocaleString() ?? "…"}</span>
            </button>
          ))}
        </div>

        <div className="grid items-start gap-6 lg:grid-cols-[2fr_1fr]">
          <section className="rounded-lg bg-white">
            <h2 className="p-4 font-semibold">{level} risk transactions (up to 100)</h2>
            <div className="max-h-[32rem] overflow-auto">
              <table className="w-full text-sm">
                <thead className="sticky top-0 bg-slate-50 text-left text-slate-500">
                  <tr>
                    <th className="px-4 py-2 font-medium">Category</th>
                    <th className="px-4 py-2 text-right font-medium">Amount</th>
                    <th className="px-4 py-2 font-medium">Score</th>
                  </tr>
                </thead>
                <tbody>
                  {rows.map((t) => (
                    <tr key={t.id} onClick={() => router.push(`/case/${t.id}`)} className="cursor-pointer border-t border-slate-100 hover:bg-slate-50">
                      <td className="px-4 py-3">
                        <Link href={`/case/${t.id}`} className="font-medium">{label(t.category)}</Link>
                        <span className="block text-xs text-slate-500">{t.time}</span>
                      </td>
                      <td className="px-4 py-3 text-right tabular-nums">{money(t.amt)}</td>
                      <td className="px-4 py-3">
                        <div className="flex items-center gap-2">
                          <div className="h-1.5 w-20 rounded-full bg-slate-200">
                            <div className={`h-full rounded-full ${bar[level]}`} style={{ width: `${t.score * 100}%` }} />
                          </div>
                          <span className="tabular-nums">{t.score.toFixed(3)}</span>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          <section className="space-y-3 rounded-lg bg-white p-4">
            <h2 className="font-semibold">High-risk alerts by category</h2>
            {categories.map(([name, n]) => (
              <div key={name} className="text-sm">
                <div className="flex justify-between">
                  <span>{label(name)}</span>
                  <span className="tabular-nums">{n}</span>
                </div>
                <div className="h-1.5 rounded-full bg-slate-700" style={{ width: `${(n / max) * 100}%` }} />
              </div>
            ))}
          </section>
        </div>
      </div>
    </main>
  );
}