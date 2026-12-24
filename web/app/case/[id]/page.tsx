"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import { API, bar, label, money, tone } from "../../ui";

type Case = {
  id: number;
  time: string;
  amt: number;
  category: string;
  score: number;
  level: string;
  action: string;
  reasons: string[];
};

export default function CasePage() {
  return (
    <Suspense fallback={<p className="p-6">Loading…</p>}>
      <CaseDetails />
    </Suspense>
  );
}

function CaseDetails() {
  const { id } = useParams<{ id: string }>();
  const [data, setData] = useState<Case | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch(`${API}/transactions/${id}`)
      .then((res) => {
        if (!res.ok) throw new Error("Transaction not found");
        return res.json();
      })
      .then(setData)
      .catch((e) => setError(e.message));
  }, [id]);

  return (
    <main className="min-h-screen bg-slate-100 px-6 py-8 text-slate-900">
      <div className="mx-auto max-w-2xl space-y-4">
        <Link className="text-sm text-slate-600 underline" href="/">Back to alerts</Link>
        {error && <p className="rounded-md bg-red-100 p-3 text-red-800">{error}</p>}
        {!data && !error && <p>Loading…</p>}
        {data && (
          <article className="space-y-6 rounded-lg bg-white p-6">
            <header>
              <span className={`rounded px-2 py-0.5 text-sm font-medium ${tone[data.level]}`}>{data.level} risk</span>
              <h1 className="mt-3 text-4xl font-semibold tabular-nums">{money(data.amt)}</h1>
              <p className="text-slate-600">{label(data.category)}</p>
              <p className="text-sm text-slate-500">{data.time}</p>
            </header>

            <div>
              <div className="flex justify-between text-sm">
                <span>Model score</span>
                <span className="tabular-nums">{data.score.toFixed(3)}</span>
              </div>
              <div className="mt-1 h-2 rounded-full bg-slate-200">
                <div className={`h-full rounded-full ${bar[data.level]}`} style={{ width: `${data.score * 100}%` }} />
              </div>
            </div>

            <p className="rounded-md bg-slate-900 p-4 text-white">Recommended action: {data.action}</p>

            <section>
              <h2 className="font-semibold">What pushed the score up</h2>
              <ul className="mt-2 divide-y divide-slate-100">
                {data.reasons.map((r) => (
                  <li key={r} className="py-2">{r}</li>
                ))}
              </ul>
            </section>
          </article>
        )}
      </div>
    </main>
  );
}