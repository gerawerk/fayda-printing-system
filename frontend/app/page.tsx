"use client";

import { useEffect, useState } from "react";
import { fetchHealth, fetchReadiness } from "@/services/api";
import type { HealthResponse, ReadinessResponse } from "@/types/health";

export default function HomePage() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [readiness, setReadiness] = useState<ReadinessResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;

    async function loadStatus() {
      try {
        const [h, r] = await Promise.all([fetchHealth(), fetchReadiness()]);
        if (active) {
          setHealth(h);
          setReadiness(r);
          setError(null);
        }
      } catch (err) {
        if (active) {
          setError(
            err instanceof Error ? err.message : "Unable to reach backend API"
          );
        }
      }
    }

    void loadStatus();
    return () => {
      active = false;
    };
  }, []);

  return (
    <main className="mx-auto max-w-4xl px-6 py-12">
      <header className="mb-8 border-b border-slate-200 pb-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
              Fayda Authorized PDF-to-CR80 Printing System
            </h1>
            <p className="mt-1 text-sm text-slate-600">
              Phase 1 — Core Infrastructure &amp; Service Health
            </p>
          </div>
          <span className="rounded-full bg-amber-100 px-3 py-1 text-xs font-medium text-amber-800">
            {health?.print_mode ?? "SAMPLE"} MODE
          </span>
        </div>
      </header>

      <section className="grid gap-4 md:grid-cols-2">
        <div className="rounded-lg border border-slate-200 bg-white p-5 shadow-xs">
          <h2 className="text-sm font-medium text-slate-500">Backend API</h2>
          {error ? (
            <p className="mt-2 text-sm text-red-600">{error}</p>
          ) : health ? (
            <dl className="mt-3 space-y-1 text-sm">
              <div className="flex justify-between">
                <dt className="text-slate-500">Status</dt>
                <dd className="font-medium text-emerald-700">{health.status}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-500">Version</dt>
                <dd className="font-mono text-slate-800">{health.version}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-500">Environment</dt>
                <dd className="text-slate-800">{health.environment}</dd>
              </div>
            </dl>
          ) : (
            <p className="mt-2 text-sm text-slate-500">Checking backend...</p>
          )}
        </div>

        <div className="rounded-lg border border-slate-200 bg-white p-5 shadow-xs">
          <h2 className="text-sm font-medium text-slate-500">
            Database Readiness
          </h2>
          {readiness ? (
            <dl className="mt-3 space-y-1 text-sm">
              <div className="flex justify-between">
                <dt className="text-slate-500">Readiness</dt>
                <dd
                  className={
                    readiness.status === "ready"
                      ? "font-medium text-emerald-700"
                      : "font-medium text-amber-700"
                  }
                >
                  {readiness.status}
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-500">PostgreSQL</dt>
                <dd className="text-slate-800">{readiness.database}</dd>
              </div>
            </dl>
          ) : (
            <p className="mt-2 text-sm text-slate-500">
              {error ? "Unavailable" : "Checking database..."}
            </p>
          )}
        </div>
      </section>
    </main>
  );
}
