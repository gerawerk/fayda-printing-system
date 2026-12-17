from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class FaydaIdentityFields(BaseModel):
    """Generic identity fields accommodated by the validation framework.

    NOTE: Official field mappings and validation rules must be sourced from
    approved Fayda specifications before production use.
    """

    amharic_name: str = Field(min_length=1, max_length=120)
    english_name: str = Field(min_length=1, max_length=120)
    ethiopian_dob: str = Field(
        min_length=8,
        max_length=20,
        description="Ethiopian DOB string (e.g. YYYY-MM-DD).",
    )
    gregorian_dob: date
    sex: Literal["M", "F", "Male", "Female", "ወንድ", "ሴት"]
    phone_number: str = Field(min_length=9, max_length=20)
    region: str = Field(min_length=1, max_length=100)
    zone_or_subcity: str = Field(min_length=1, max_length=100)
    woreda_or_kebele: str = Field(min_length=1, max_length=100)
    fcn: str = Field(min_length=4, max_length=32, description="Fayda Card Number.")


class ValidationIssue(BaseModel):
    """Single field-level validation error or warning."""

    field: str
    severity: Literal["error", "warning"]
    code: str
    message: str


class IdentityValidationResult(BaseModel):
    """Result of validating extracted or submitted identity fields."""

    is_valid: bool
    mode: Literal["SAMPLE", "OFFICIAL"]
    issues: list[ValidationIssue] = Field(default_factory=list)
