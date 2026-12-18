"use client";

import type { FaydaIdentityFields } from "@/types/documents";

interface SampleCardPreviewProps {
  fields: FaydaIdentityFields;
}

export function SampleCardPreview({ fields }: SampleCardPreviewProps) {
  return (
    <div className="rounded-lg border border-slate-200 bg-white p-6 shadow-xs">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="text-base font-semibold text-slate-900">
            4. CR80 Non-Official SAMPLE Preview
          </h2>
          <p className="mt-1 text-xs text-slate-500">
            Preview only (85.6 × 53.98 mm ratio). Printing is not initiated from
            this view.
          </p>
        </div>
        <span className="rounded-full bg-amber-100 px-3 py-1 text-xs font-semibold text-amber-800">
          SAMPLE — NOT AN OFFICIAL ID
        </span>
      </div>

      <div className="mt-5 grid gap-6 md:grid-cols-2">
        {/* Front SAMPLE */}
        <div
          className="relative overflow-hidden rounded-xl border border-slate-300 bg-gradient-to-br from-slate-50 to-slate-100 p-4 shadow-sm"
          style={{ aspectRatio: "85.6 / 53.98" }}
        >
          <div className="pointer-events-none absolute inset-0 flex items-center justify-center opacity-15">
            <span className="-rotate-12 text-lg font-bold tracking-widest text-amber-700">
              SAMPLE ONLY
            </span>
          </div>
          <div className="flex items-center justify-between border-b border-slate-200 pb-1.5">
            <span className="text-xs font-semibold text-slate-700">
              CR80 FRONT (SAMPLE)
            </span>
            <span className="font-mono text-[11px] text-slate-500">
              85.6 × 53.98 mm
            </span>
          </div>
          <div className="mt-3 flex gap-3">
            <div className="flex h-20 w-16 shrink-0 items-center justify-center rounded border border-dashed border-slate-400 bg-white text-[10px] text-slate-400">
              PHOTO
            </div>
            <div className="min-w-0 space-y-1 text-xs text-slate-800">
              <p className="truncate font-semibold">{fields.amharic_name}</p>
              <p className="truncate font-medium">{fields.english_name}</p>
              <p className="text-[11px] text-slate-600">
                DOB (EC): {fields.ethiopian_dob} · (GC): {fields.gregorian_dob}
              </p>
              <p className="text-[11px] text-slate-600">Sex: {fields.sex}</p>
            </div>
          </div>
        </div>

        {/* Back SAMPLE */}
        <div
          className="relative overflow-hidden rounded-xl border border-slate-300 bg-gradient-to-br from-slate-50 to-slate-100 p-4 shadow-sm"
          style={{ aspectRatio: "85.6 / 53.98" }}
        >
          <div className="pointer-events-none absolute inset-0 flex items-center justify-center opacity-15">
            <span className="-rotate-12 text-lg font-bold tracking-widest text-amber-700">
              SAMPLE ONLY
            </span>
          </div>
          <div className="flex items-center justify-between border-b border-slate-200 pb-1.5">
            <span className="text-xs font-semibold text-slate-700">
              CR80 BACK (SAMPLE)
            </span>
            <span className="font-mono text-[11px] text-slate-500">
              FCN: {fields.fcn}
            </span>
          </div>
          <div className="mt-3 flex items-start justify-between gap-3">
            <div className="space-y-1 text-xs text-slate-700">
              <p>Region: {fields.region}</p>
              <p>Zone/Sub-city: {fields.zone_or_subcity}</p>
              <p>Woreda/Kebele: {fields.woreda_or_kebele}</p>
              <p>Phone: {fields.phone_number}</p>
            </div>
            <div className="flex h-16 w-16 shrink-0 items-center justify-center rounded border border-dashed border-slate-400 bg-white text-[10px] text-slate-400">
              QR SLOT
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
