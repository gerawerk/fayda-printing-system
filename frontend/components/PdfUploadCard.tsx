"use client";

import { useRef, useState } from "react";
import { Upload, FileText, AlertCircle, Loader2 } from "lucide-react";

interface PdfUploadCardProps {
  onInspect: (file: File) => Promise<void>;
  isLoading: boolean;
  error: string | null;
}

const MAX_BYTES = 10 * 1024 * 1024;

export function PdfUploadCard({
  onInspect,
  isLoading,
  error,
}: PdfUploadCardProps) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [localError, setLocalError] = useState<string | null>(null);
  const [selectedName, setSelectedName] = useState<string | null>(null);

  async function handleFile(file: File | undefined) {
    if (!file) return;
    setLocalError(null);

    if (!file.name.toLowerCase().endsWith(".pdf")) {
      setLocalError("Only .pdf files are accepted.");
      return;
    }
    if (file.size > MAX_BYTES) {
      setLocalError("File exceeds the 10 MB upload limit.");
      return;
    }

    setSelectedName(file.name);
    await onInspect(file);
  }

  const displayError = localError ?? error;

  return (
    <div className="rounded-lg border border-slate-200 bg-white p-6 shadow-xs">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h2 className="text-base font-semibold text-slate-900">
            1. Upload Digital e-Fayda PDF
          </h2>
          <p className="mt-1 text-sm text-slate-600">
            Processed strictly in-memory on the backend. Original PDFs are never
            stored on disk.
          </p>
        </div>
      </div>

      <div
        onDragOver={(e) => e.preventDefault()}
        onDrop={(e) => {
          e.preventDefault();
          void handleFile(e.dataTransfer.files[0]);
        }}
        className="mt-4 flex flex-col items-center justify-center rounded-lg border-2 border-dashed border-slate-300 bg-slate-50 px-6 py-8 text-center"
      >
        {isLoading ? (
          <Loader2 className="h-8 w-8 animate-spin text-slate-600" />
        ) : (
          <Upload className="h-8 w-8 text-slate-500" />
        )}
        <p className="mt-3 text-sm font-medium text-slate-800">
          {isLoading
            ? "Inspecting PDF in memory..."
            : "Drag and drop a PDF here, or select a file"}
        </p>
        {selectedName && (
          <p className="mt-1 flex items-center gap-1.5 text-xs text-slate-500">
            <FileText className="h-3.5 w-3.5" />
            {selectedName}
          </p>
        )}

        <input
          ref={inputRef}
          type="file"
          accept="application/pdf,.pdf"
          className="hidden"
          onChange={(e) => void handleFile(e.target.files?.[0])}
        />
        <button
          type="button"
          disabled={isLoading}
          onClick={() => inputRef.current?.click()}
          className="mt-4 rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-50"
        >
          Choose PDF File
        </button>
      </div>

      {displayError && (
        <div className="mt-4 flex items-start gap-2 rounded-md border border-red-200 bg-red-50 p-3 text-sm text-red-700">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
          <span>{displayError}</span>
        </div>
      )}
    </div>
  );
}
