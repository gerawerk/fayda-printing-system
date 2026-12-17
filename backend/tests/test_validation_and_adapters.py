"""Tests for Fayda adapters, SAMPLE mode, and generic field validation."""

from datetime import date

import pytest
from fastapi.testclient import TestClient

from app.adapters.official_stub import (
    OfficialAssetAdapter,
    OfficialDocumentAdapter,
    OfficialTemplateAdapter,
)
from app.adapters.sample_adapter import (
    SAMPLE_IDENTITY_PAYLOAD,
    SampleAssetAdapter,
    SampleDocumentAdapter,
    SampleTemplateAdapter,
)
from app.main import create_app
from app.schemas.fayda import FaydaIdentityFields
from app.services.identity_validator import validate_identity_fields


def test_sample_adapters_return_synthetic_data_and_passthrough_bytes() -> None:
    doc_adapter = SampleDocumentAdapter()
    parsed = doc_adapter.parse({"pages": [{"page_number": 1}]})
    assert parsed["mode"] == "SAMPLE"
    assert parsed["source_pages"] == 1

    asset_adapter = SampleAssetAdapter()
    raw = b"raw-portrait-bytes"
    assert asset_adapter.process_portrait(raw) == raw

    template_spec = SampleTemplateAdapter().get_layout_spec()
    assert template_spec["watermark"] == "SAMPLE - NOT AN OFFICIAL ID"
    assert template_spec["card_width_mm"] == 85.6
    assert template_spec["card_height_mm"] == 53.98


def test_official_stubs_raise_not_implemented() -> None:
    with pytest.raises(NotImplementedError):
        OfficialDocumentAdapter().parse({})
    with pytest.raises(NotImplementedError):
        OfficialAssetAdapter().process_portrait(b"img")
    with pytest.raises(NotImplementedError):
        OfficialTemplateAdapter().get_layout_spec()


def test_validate_identity_fields_accepts_valid_sample_and_catches_errors() -> None:
    valid_fields = FaydaIdentityFields(**SAMPLE_IDENTITY_PAYLOAD)
    ok_result = validate_identity_fields(valid_fields, mode="SAMPLE")
    assert ok_result.is_valid is True
    assert any(i.code == "SAMPLE_MODE_ACTIVE" for i in ok_result.issues)

    bad_fields = FaydaIdentityFields(
        amharic_name="No Ethiopic Here",
        english_name="12345",
        ethiopian_dob="1990-01-01",
        gregorian_dob=date(1997, 9, 11),
        sex="M",
        phone_number="123456789",
        region="Addis Ababa",
        zone_or_subcity="Bole",
        woreda_or_kebele="Woreda 03",
        fcn="0000-0000",
    )
    bad_result = validate_identity_fields(bad_fields, mode="SAMPLE")
    assert bad_result.is_valid is False
    codes = {issue.code for issue in bad_result.issues}
    assert {
        "MISSING_ETHIOPIC_SCRIPT",
        "MISSING_LATIN_SCRIPT",
        "INVALID_PHONE_FORMAT",
    }.issubset(codes)


def test_validation_endpoints() -> None:
    client = TestClient(create_app())
    sample_res = client.get("/api/v1/validation/sample")
    assert sample_res.status_code == 200
    assert sample_res.json()["validation"]["is_valid"] is True

    post_res = client.post("/api/v1/validation/fields", json=SAMPLE_IDENTITY_PAYLOAD)
    assert post_res.status_code == 200
    assert post_res.json()["is_valid"] is True
