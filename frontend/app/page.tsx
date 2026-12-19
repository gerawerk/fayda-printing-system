"use client";

import { useEffect, useState } from "react";
import { IdentityReviewForm } from "@/components/IdentityReviewForm";
import { InspectionSummary } from "@/components/InspectionSummary";
import { PdfUploadCard } from "@/components/PdfUploadCard";
import { SampleCardPreview } from "@/components/SampleCardPreview";
import {
  fetchHealth,
  fetchReadiness,
  fetchSamplePayload,
  inspectPdf,
  validateIdentityFields,
} from "@/services/api";
import type {
  FaydaIdentityFields,
  IdentityValidationResult,
  PdfInspectionResult,
} from "@/types/documents";
import type { HealthResponse, ReadinessResponse } from "@/types/health";

const FALLBACK_SAMPLE_FIELDS: FaydaIdentityFields = {
  amharic_name: "ናሙና ተጠቃሚ አበበ",
  english_name: "SAMPLE USER ABEBE",
  ethiopian_dob: "1990-01-01",
  gregorian_dob: "1997-09-11",
  sex: "M",
  phone_number: "+251911000000",
  region: "Addis Ababa",
  zone_or_subcity: "Bole",
  woreda_or_kebele: "Woreda 03",
  fcn: "0000-0000-0000-0000",
};

export default function HomePage() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [readiness, setReadiness] = useState<ReadinessResponse | null>(null);
  const [statusError, setStatusError] = useState<string | null>(null);

  const [inspection, setInspection] = useState<PdfInspectionResult | null>(null);
  const [inspecting, setInspecting] = useState(false);
  const [inspectError, setInspectError] = useState<string | null>(null);

  const [fields, setFields] = useState<FaydaIdentityFields>(FALLBACK_SAMPLE_FIELDS);
  const [validation, setValidation] = useState<IdentityValidationResult | null>(
    null
  );

  useEffect(() => {
    let active = true;

    async function loadInitial() {
      try {
        const [h, r, sample] = await Promise.all([
          fetchHealth(),
          fetchReadiness(),
          fetchSamplePayload(),
        ]);
        if (active) {
          setHealth(h);
          setReadiness(r);
          setFields(sample.fields);
          setValidation(sample.validation);
          setStatusError(null);
        }
      } catch (err) {
        if (active) {
          setStatusError(
            err instanceof Error ? err.message : "Unable to reach backend API"
          );
        }
      }
    }

    void loadInitial();
    return () => {
      active = false;
    };
  }, []);

  async function handleInspect(file: File) {
    setInspecting(true);
    setInspectError(null);
    try {
      const result = await inspectPdf(file);
      setInspection(result);
    } catch (err) {
      setInspection(null);
      setInspectError(
        err instanceof Error ? err.message : "Failed to inspect PDF"
      );
    } finally {
      setInspecting(false);
    }
  }

  async function handleValidate(submitted: FaydaIdentityFields) {
    setFields(submitted);
    const result = await validateIdentityFields(submitted);
    setValidation(result);
  }

  return (
    <main className="mx-auto max-w-5xl space-y-6 px-6 py-10">
      <header className="border-b border-slate-200 pb-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
              Fayda Authorized PDF-to-CR80 Printing System
            </h1>
            <p className="mt-1 text-sm text-slate-600">
              In-memory PDF Inspection, Field Validation &amp; Non-Official{" "}
              SAMPLE Preview
            </p>
          </div>
          <div className="flex items-center gap-2">
            <span className="rounded-full bg-amber-100 px-3 py-1 text-xs font-medium text-amber-800">
              {health?.print_mode ?? "SAMPLE"} MODE
            </span>
            <span
              className={`rounded-full px-3 py-1 text-xs font-medium ${
                statusError
                  ? "bg-red-100 text-red-700"
                  : readiness?.status === "ready"
                    ? "bg-emerald-100 text-emerald-800"
                    : "bg-slate-100 text-slate-700"
              }`}
            >
              {statusError
                ? "API Offline"
                : `API ${health?.status ?? "..."} · DB ${readiness?.database ?? "..."}`}
            </span>
          </div>
        </div>
      </header>

      <PdfUploadCard
        onInspect={handleInspect}
        isLoading={inspecting}
        error={inspectError}
      />

      {inspection && <InspectionSummary inspection={inspection} />}

      <IdentityReviewForm
        initialFields={fields}
        validation={validation}
        onValidate={handleValidate}
        onChangePreview={setFields}
      />

      <SampleCardPreview fields={fields} />
    </main>
  );
}
