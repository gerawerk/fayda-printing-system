"""Generic identity-field validation framework (specification-agnostic)."""

import re
from typing import Literal

from app.schemas.fayda import (
    FaydaIdentityFields,
    IdentityValidationResult,
    ValidationIssue,
)

ETHIOPIC_CHAR_RE = re.compile(r"[\u1200-\u137F\u1380-\u139F\u2D80-\u2DDF\uAB00-\uAB2F]")
LATIN_CHAR_RE = re.compile(r"[A-Za-z]")
ETHIOPIAN_PHONE_RE = re.compile(r"^(?:\+251|0)(?:9|7)\d{8}$")
FCN_GENERIC_RE = re.compile(r"^[A-Za-z0-9\- ]{8,32}$")


def validate_identity_fields(
    fields: FaydaIdentityFields,
    *,
    mode: Literal["SAMPLE", "OFFICIAL"] = "SAMPLE",
) -> IdentityValidationResult:
    """Validate identity fields using generic baseline rules.

    Official Fayda field rules should replace or extend these checks once
    approved specifications are integrated.
    """
    issues: list[ValidationIssue] = []

    if not ETHIOPIC_CHAR_RE.search(fields.amharic_name):
        issues.append(
            ValidationIssue(
                field="amharic_name",
                severity="error",
                code="MISSING_ETHIOPIC_SCRIPT",
                message="Amharic name must contain Ethiopic script characters.",
            )
        )

    if not LATIN_CHAR_RE.search(fields.english_name):
        issues.append(
            ValidationIssue(
                field="english_name",
                severity="error",
                code="MISSING_LATIN_SCRIPT",
                message="English name must contain Latin alphabet characters.",
            )
        )

    normalized_phone = re.sub(r"[\s\-()]", "", fields.phone_number)
    if not ETHIOPIAN_PHONE_RE.match(normalized_phone):
        issues.append(
            ValidationIssue(
                field="phone_number",
                severity="error",
                code="INVALID_PHONE_FORMAT",
                message="Phone number must match +2519/7XXXXXXXX or 09/07XXXXXXXX.",
            )
        )

    if not FCN_GENERIC_RE.match(fields.fcn.strip()):
        issues.append(
            ValidationIssue(
                field="fcn",
                severity="error",
                code="INVALID_FCN_FORMAT",
                message="FCN does not match expected alphanumeric length (8-32 chars).",
            )
        )

    if mode == "SAMPLE":
        issues.append(
            ValidationIssue(
                field="_mode",
                severity="warning",
                code="SAMPLE_MODE_ACTIVE",
                message="Running in SAMPLE mode; official Fayda spec validation is pending.",
            )
        )

    has_errors = any(issue.severity == "error" for issue in issues)
    return IdentityValidationResult(
        is_valid=not has_errors,
        mode=mode,
        issues=issues,
    )
