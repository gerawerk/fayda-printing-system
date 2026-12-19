export interface PdfMetadata {
  title: string | null;
  author: string | null;
  subject: string | null;
  creator: string | null;
  producer: string | null;
  creation_date: string | null;
  mod_date: string | null;
  pdf_format: string | null;
  page_count: number;
}

export interface EmbeddedImageInfo {
  xref: number;
  width: number;
  height: number;
  ext: string;
  colorspace: string;
  bpc: number;
  size_bytes: number;
  sha256: string;
}

export interface PageInspection {
  page_number: number;
  width_pt: number;
  height_pt: number;
  width_mm: number;
  height_mm: number;
  is_a4_approx: boolean;
  text_length: number;
  has_ethiopic_text: boolean;
  has_latin_text: boolean;
  extracted_text: string;
  images: EmbeddedImageInfo[];
}

export interface PdfInspectionResult {
  file_size_bytes: number;
  file_sha256: string;
  is_scanned_pdf: boolean;
  metadata: PdfMetadata;
  pages: PageInspection[];
  total_images: number;
  has_ethiopic_text: boolean;
  has_latin_text: boolean;
}

export interface FaydaIdentityFields {
  amharic_name: string;
  english_name: string;
  ethiopian_dob: string;
  gregorian_dob: string;
  sex: "M" | "F" | "Male" | "Female" | "ወንድ" | "ሴት";
  phone_number: string;
  region: string;
  zone_or_subcity: string;
  woreda_or_kebele: string;
  fcn: string;
}

export interface ValidationIssue {
  field: string;
  severity: "error" | "warning";
  code: string;
  message: string;
}

export interface IdentityValidationResult {
  is_valid: boolean;
  mode: "SAMPLE" | "OFFICIAL";
  issues: ValidationIssue[];
}

export interface SamplePayloadResponse {
  fields: FaydaIdentityFields;
  validation: IdentityValidationResult;
  layout: {
    mode: string;
    watermark: string;
    card_width_mm: number;
    card_height_mm: number;
    target_dpi: number;
  };
}
