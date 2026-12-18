import type {
  FaydaIdentityFields,
  IdentityValidationResult,
  PdfInspectionResult,
  SamplePayloadResponse,
} from "@/types/documents";
import type { HealthResponse, ReadinessResponse } from "@/types/health";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

interface ApiErrorPayload {
  detail?: { code?: string; message?: string } | string;
}

async function parseErrorMessage(res: Response, fallback: string): Promise<string> {
  try {
    const body = (await res.json()) as ApiErrorPayload;
    if (typeof body.detail === "string") {
      return body.detail;
    }
    if (body.detail?.message) {
      return body.detail.code
        ? `[${body.detail.code}] ${body.detail.message}`
        : body.detail.message;
    }
  } catch {
    // Ignore non-JSON error responses
  }
  return `${fallback} (HTTP ${res.status})`;
}

export async function fetchHealth(): Promise<HealthResponse> {
  const res = await fetch(`${API_BASE_URL}/health`, { cache: "no-store" });
  if (!res.ok) {
    throw new Error(`Health check failed with status ${res.status}`);
  }
  return res.json() as Promise<HealthResponse>;
}

export async function fetchReadiness(): Promise<ReadinessResponse> {
  const res = await fetch(`${API_BASE_URL}/ready`, { cache: "no-store" });
  if (!res.ok && res.status !== 503) {
    throw new Error(`Readiness check failed with status ${res.status}`);
  }
  return res.json() as Promise<ReadinessResponse>;
}

export async function inspectPdf(file: File): Promise<PdfInspectionResult> {
  const formData = new FormData();
  formData.append("file", file);

  const res = await fetch(`${API_BASE_URL}/documents/inspect`, {
    method: "POST",
    body: formData,
  });
  if (!res.ok) {
    throw new Error(await parseErrorMessage(res, "PDF inspection failed"));
  }
  return res.json() as Promise<PdfInspectionResult>;
}

export async function fetchSamplePayload(): Promise<SamplePayloadResponse> {
  const res = await fetch(`${API_BASE_URL}/validation/sample`, {
    cache: "no-store",
  });
  if (!res.ok) {
    throw new Error(await parseErrorMessage(res, "Failed to load SAMPLE payload"));
  }
  return res.json() as Promise<SamplePayloadResponse>;
}

export async function validateIdentityFields(
  fields: FaydaIdentityFields
): Promise<IdentityValidationResult> {
  const res = await fetch(`${API_BASE_URL}/validation/fields`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(fields),
  });
  if (!res.ok) {
    throw new Error(await parseErrorMessage(res, "Field validation failed"));
  }
  return res.json() as Promise<IdentityValidationResult>;
}
