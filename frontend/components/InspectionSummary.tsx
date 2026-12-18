"use client";

import type { PdfInspectionResult } from "@/types/documents";

interface InspectionSummaryProps {
  inspection: PdfInspectionResult;
}

export function InspectionSummary({ inspection }: InspectionSummaryProps) {
  return (
    <div className="rounded-lg border border-slate-200 bg-white p-6 shadow-xs">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-base font-semibold text-slate-900">
          2. PDF Inspection Summary
        </h2>
        <div className="flex flex-wrap gap-2 text-xs">
          <span className="rounded-full bg-slate-100 px-2.5 py-1 font-medium text-slate-700">
            {inspection.metadata.page_count} page(s)
          </span>
          <span className="rounded-full bg-slate-100 px-2.5 py-1 font-medium text-slate-700">
            {inspection.total_images} image(s)
          </span>
          {inspection.has_ethiopic_text && (
            <span className="rounded-full bg-emerald-100 px-2.5 py-1 font-medium text-emerald-800">
              Ethiopic Text Detected
            </span>
          )}
          {inspection.has_latin_text && (
            <span className="rounded-full bg-sky-100 px-2.5 py-1 font-medium text-sky-800">
              Latin Text Detected
            </span>
          )}
        </div>
      </div>

      <dl className="mt-4 grid gap-3 text-sm sm:grid-cols-3">
        <div className="rounded-md bg-slate-50 p-3">
          <dt className="text-xs text-slate-500">File Size</dt>
          <dd className="mt-0.5 font-mono text-slate-800">
            {(inspection.file_size_bytes / 1024).toFixed(1)} KB
          </dd>
        </div>
        <div className="rounded-md bg-slate-50 p-3">
          <dt className="text-xs text-slate-500">PDF Format</dt>
          <dd className="mt-0.5 font-mono text-slate-800">
            {inspection.metadata.pdf_format ?? "Unknown"}
          </dd>
        </div>
        <div className="rounded-md bg-slate-50 p-3">
          <dt className="text-xs text-slate-500">SHA-256 (Prefix)</dt>
          <dd className="mt-0.5 font-mono text-slate-800">
            {inspection.file_sha256.slice(0, 16)}...
          </dd>
        </div>
      </dl>

      <div className="mt-4 space-y-3">
        {inspection.pages.map((page) => (
          <details
            key={page.page_number}
            className="rounded-md border border-slate-200 p-3 text-sm"
          >
            <summary className="cursor-pointer font-medium text-slate-800">
              Page {page.page_number} — {page.width_mm} × {page.height_mm} mm
              {page.is_a4_approx ? " (A4)" : ""} · {page.text_length} chars ·{" "}
              {page.images.length} embedded image(s)
            </summary>
            <pre className="mt-3 max-h-48 overflow-auto whitespace-pre-wrap rounded-sm bg-slate-50 p-3 text-xs text-slate-700">
              {page.extracted_text || "(No accessible text on this page)"}
            </pre>
          </details>
        ))}
      </div>
    </div>
  );
}
