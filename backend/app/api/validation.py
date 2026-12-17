"""Validation and SAMPLE-adapter endpoints."""

from fastapi import APIRouter, Depends

from app.adapters.sample_adapter import SAMPLE_IDENTITY_PAYLOAD, SampleTemplateAdapter
from app.core.config import Settings, get_settings
from app.schemas.fayda import FaydaIdentityFields, IdentityValidationResult
from app.services.identity_validator import validate_identity_fields

router = APIRouter(prefix="/validation", tags=["Validation"])


@router.get(
    "/sample",
    summary="Return synthetic SAMPLE identity payload and layout metadata",
)
def get_sample_payload() -> dict[str, object]:
    """Provide non-official SAMPLE data for frontend review and preview."""
    sample_fields = FaydaIdentityFields(**SAMPLE_IDENTITY_PAYLOAD)
    validation = validate_identity_fields(sample_fields, mode="SAMPLE")
    layout = SampleTemplateAdapter().get_layout_spec()
    return {
        "fields": sample_fields.model_dump(mode="json"),
        "validation": validation.model_dump(mode="json"),
        "layout": layout,
    }


@router.post(
    "/fields",
    response_model=IdentityValidationResult,
    summary="Validate identity fields against generic rules",
)
def validate_fields(
    payload: FaydaIdentityFields,
    settings: Settings = Depends(get_settings),
) -> IdentityValidationResult:
    """Validate submitted identity fields using the active print mode."""
    return validate_identity_fields(payload, mode=settings.print_mode)
