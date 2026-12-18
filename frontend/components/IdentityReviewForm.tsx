"use client";

import { useEffect } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import type {
  FaydaIdentityFields,
  IdentityValidationResult,
} from "@/types/documents";

const identitySchema = z.object({
  amharic_name: z.string().min(1, "Amharic name is required"),
  english_name: z.string().min(1, "English name is required"),
  ethiopian_dob: z.string().min(8, "Ethiopian DOB is required"),
  gregorian_dob: z.string().min(8, "Gregorian DOB is required"),
  sex: z.enum(["M", "F", "Male", "Female", "ወንድ", "ሴት"]),
  phone_number: z.string().min(9, "Phone number is required"),
  region: z.string().min(1, "Region is required"),
  zone_or_subcity: z.string().min(1, "Zone/Sub-city is required"),
  woreda_or_kebele: z.string().min(1, "Woreda/Kebele is required"),
  fcn: z.string().min(4, "FCN is required"),
});

interface IdentityReviewFormProps {
  initialFields: FaydaIdentityFields;
  validation: IdentityValidationResult | null;
  onValidate: (fields: FaydaIdentityFields) => Promise<void>;
  onChangePreview: (fields: FaydaIdentityFields) => void;
}

export function IdentityReviewForm({
  initialFields,
  validation,
  onValidate,
  onChangePreview,
}: IdentityReviewFormProps) {
  const {
    register,
    handleSubmit,
    reset,
    watch,
    formState: { errors, isSubmitting },
  } = useForm<FaydaIdentityFields>({
    resolver: zodResolver(identitySchema),
    defaultValues: initialFields,
  });

  useEffect(() => {
    reset(initialFields);
  }, [initialFields, reset]);

  useEffect(() => {
    const subscription = watch((values) => {
      if (values.english_name && values.amharic_name) {
        onChangePreview(values as FaydaIdentityFields);
      }
    });
    return () => subscription.unsubscribe();
  }, [watch, onChangePreview]);

  const fieldRows: Array<{
    name: keyof FaydaIdentityFields;
    label: string;
    type?: string;
  }> = [
    { name: "amharic_name", label: "Amharic Name" },
    { name: "english_name", label: "English Name" },
    { name: "ethiopian_dob", label: "Ethiopian DOB (YYYY-MM-DD)" },
    { name: "gregorian_dob", label: "Gregorian DOB (YYYY-MM-DD)", type: "date" },
    { name: "phone_number", label: "Phone Number" },
    { name: "region", label: "Region" },
    { name: "zone_or_subcity", label: "Zone / Sub-city" },
    { name: "woreda_or_kebele", label: "Woreda / Kebele" },
    { name: "fcn", label: "FCN (Fayda Card Number)" },
  ];

  return (
    <form
      onSubmit={handleSubmit(onValidate)}
      className="rounded-lg border border-slate-200 bg-white p-6 shadow-xs"
    >
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-base font-semibold text-slate-900">
            3. Authorized Data Review &amp; Validation
          </h2>
          <p className="mt-1 text-xs text-slate-500">
            Using SAMPLE fields until official Fayda PDF mappings are approved.
          </p>
        </div>
        <button
          type="submit"
          disabled={isSubmitting}
          className="rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-50"
        >
          {isSubmitting ? "Validating..." : "Validate Fields"}
        </button>
      </div>

      <div className="mt-4 grid gap-4 sm:grid-cols-2">
        {fieldRows.map((row) => (
          <div key={row.name}>
            <label className="block text-xs font-medium text-slate-700">
              {row.label}
            </label>
            <input
              type={row.type ?? "text"}
              {...register(row.name)}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm text-slate-900 focus:border-slate-500 focus:outline-none"
            />
            {errors[row.name] && (
              <p className="mt-1 text-xs text-red-600">
                {errors[row.name]?.message}
              </p>
            )}
          </div>
        ))}

        <div>
          <label className="block text-xs font-medium text-slate-700">Sex</label>
          <select
            {...register("sex")}
            className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm text-slate-900 focus:border-slate-500 focus:outline-none"
          >
            <option value="M">M</option>
            <option value="F">F</option>
            <option value="Male">Male</option>
            <option value="Female">Female</option>
            <option value="ወንድ">ወንድ</option>
            <option value="ሴት">ሴት</option>
          </select>
        </div>
      </div>

      {validation && (
        <div className="mt-4 space-y-2">
          <div
            className={`rounded-md px-3 py-2 text-sm font-medium ${
              validation.is_valid
                ? "bg-emerald-50 text-emerald-800"
                : "bg-red-50 text-red-800"
            }`}
          >
            Validation Status: {validation.is_valid ? "Valid" : "Invalid"} (
            {validation.mode} mode)
          </div>
          {validation.issues.map((issue, idx) => (
            <div
              key={`${issue.code}-${idx}`}
              className={`rounded-md px-3 py-2 text-xs ${
                issue.severity === "error"
                  ? "bg-red-50 text-red-700"
                  : "bg-amber-50 text-amber-800"
              }`}
            >
              <strong>[{issue.code}]</strong> ({issue.field}): {issue.message}
            </div>
          ))}
        </div>
      )}
    </form>
  );
}
