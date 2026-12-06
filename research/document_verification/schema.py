"""Domain schema for the PT Liliang supplier-document research pilot.

This module mirrors the 23 November 2026 supplier-catalog guide. AI findings
are advisory; official catalog/evidence decisions remain human-controlled.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
import re


class EvidenceType(StrEnum):
    TDS = "TDS"
    COA = "COA"
    SDS = "SDS"
    HALAL_CERT = "HALAL_CERT"
    ALLERGEN = "ALLERGEN"
    GMO = "GMO"
    REGULATORY = "REGULATORY"
    OTHER = "OTHER"


class EvidenceReviewStatus(StrEnum):
    PENDING = "PENDING"
    VERIFIED = "VERIFIED"
    EXPIRED = "EXPIRED"
    CONFLICT = "CONFLICT"
    REJECTED = "REJECTED"


class TechnicalVerificationStatus(StrEnum):
    NOT_REVIEWED = "NOT_REVIEWED"
    IN_REVIEW = "IN_REVIEW"
    VERIFIED = "VERIFIED"
    CONDITIONAL = "CONDITIONAL"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"
    REJECTED = "REJECTED"


class CandidateFinding(StrEnum):
    SUPPORTED_CANDIDATE = "SUPPORTED_CANDIDATE"
    CONFLICT_CANDIDATE = "CONFLICT_CANDIDATE"
    EXPIRED_CANDIDATE = "EXPIRED_CANDIDATE"
    SCOPE_MISMATCH_CANDIDATE = "SCOPE_MISMATCH_CANDIDATE"
    MISSING_EVIDENCE = "MISSING_EVIDENCE"
    NEEDS_HUMAN_REVIEW = "NEEDS_HUMAN_REVIEW"


# Exact field vocabulary from 01_SUPPLIER_CATALOG (A:BD) in the guide.
SUPPLIER_CATALOG_FIELDS = (
    "supplier_id", "supplier_name", "supplier_sku", "manufacturer_name",
    "manufacturer_product_name", "internal_sku", "product_name_official",
    "product_type", "product_grade", "physical_form", "intended_application",
    "product_description_verbatim", "composition_ingredient", "composition_cas",
    "composition_percentage", "flavor_profile", "color", "odor", "appearance",
    "solubility", "ph_value", "ph_conditions", "density_value", "density_unit",
    "specific_gravity", "melting_point_c", "boiling_point_c", "flash_point_c",
    "moisture_pct", "shelf_life_months", "storage_conditions", "country_of_origin",
    "allergen_status", "gmo_status", "halal_status", "halal_certificate_id",
    "kosher_status", "food_grade_status", "pharma_grade_status", "regulatory_standard",
    "packaging_size", "packaging_unit", "moq", "moq_unit", "lead_time_days",
    "tds_evidence_id", "coa_evidence_id", "sds_evidence_id", "supplier_revision",
    "effective_date", "source_record_date", "technical_verification_status",
    "verified_by_role", "verified_at", "unresolved_questions", "notes",
)

# Exact field vocabulary from 02_TECHNICAL_EVIDENCE (A:T) in the guide.
TECHNICAL_EVIDENCE_FIELDS = (
    "evidence_id", "internal_sku", "supplier_id", "supplier_sku", "evidence_type",
    "document_title", "document_number", "document_version", "issue_date", "expiry_date",
    "page_or_section", "field_supported", "verbatim_value", "source_file_name",
    "private_storage_uri", "file_sha256", "review_status", "reviewed_by_role",
    "review_date", "discrepancy_note",
)

# These fields may be extracted as candidate claims inside an evidence list, but
# an LLM must not write them directly into the authoritative workbook/ERP row.
# Supplier/internal IDs are resolved from approved master data, and status or
# approval fields are assigned only by the authorized Technical workflow.
HUMAN_CONTROLLED_FIELDS = frozenset(
    {
        "supplier_id",
        "internal_sku",
        "allergen_status",
        "gmo_status",
        "halal_status",
        "halal_certificate_id",
        "kosher_status",
        "food_grade_status",
        "pharma_grade_status",
        "regulatory_standard",
        "tds_evidence_id",
        "coa_evidence_id",
        "sds_evidence_id",
        "technical_verification_status",
        "verified_by_role",
        "verified_at",
        "review_status",
        "reviewed_by_role",
        "review_date",
    }
)


@dataclass(frozen=True, slots=True)
class ExtractedField:
    """One claim extracted from a document, with its source locator."""

    field_supported: str
    raw_value: str
    verbatim_value: str
    page_or_section: str | None
    unit: str | None = None
    normalized_value: str | None = None
    context: str | None = None
    extraction_method: str = "UNSPECIFIED"
    warnings: tuple[str, ...] = ()

    @property
    def has_traceable_evidence(self) -> bool:
        return bool(self.page_or_section and self.verbatim_value.strip())


@dataclass(frozen=True, slots=True)
class DocumentMetadataClaim:
    """A document-level metadata value with its own source quote and locator."""

    metadata_field: str
    raw_value: str
    verbatim_value: str
    page_or_section: str | None
    extraction_method: str = "UNSPECIFIED"

    @property
    def has_traceable_evidence(self) -> bool:
        return bool(self.page_or_section and self.verbatim_value.strip())


@dataclass(frozen=True, slots=True)
class DocumentExtraction:
    """Machine extraction result; this is not a verified evidence record."""

    source_file_name: str
    file_sha256: str
    evidence_type: EvidenceType
    supplier_id: str | None
    supplier_sku: str | None
    internal_sku: str | None
    document_title: str | None
    document_number: str | None
    document_version: str | None
    issue_date: str | None
    expiry_date: str | None
    fields: tuple[ExtractedField, ...] = ()
    extraction_method: str = "UNSPECIFIED"
    model_version: str | None = None
    run_id: str | None = None

    def validate_integrity(self) -> None:
        if not self.source_file_name.strip():
            raise ValueError("source_file_name is required")
        if not re.fullmatch(r"[0-9a-fA-F]{64}", self.file_sha256):
            raise ValueError("file_sha256 must be a 64-character hexadecimal SHA-256")
        if not isinstance(self.evidence_type, EvidenceType):
            raise ValueError("evidence_type must use the controlled EvidenceType vocabulary")
        for item in self.fields:
            if item.field_supported not in SUPPLIER_CATALOG_FIELDS:
                raise ValueError(f"unsupported catalog field: {item.field_supported}")


@dataclass(frozen=True, slots=True)
class EvidenceRecord:
    """Workbook-aligned evidence row; official review starts at PENDING."""

    evidence_id: str
    internal_sku: str | None
    supplier_id: str
    supplier_sku: str
    evidence_type: EvidenceType
    document_title: str | None
    document_number: str | None
    document_version: str | None
    issue_date: str | None
    expiry_date: str | None
    page_or_section: str
    field_supported: str
    verbatim_value: str
    source_file_name: str
    private_storage_uri: str
    file_sha256: str
    review_status: EvidenceReviewStatus = EvidenceReviewStatus.PENDING
    reviewed_by_role: str | None = None
    review_date: str | None = None
    discrepancy_note: str | None = None


def reject_ai_decision_fields(payload: dict) -> None:
    """Prevent an AI payload from writing authoritative workbook fields."""
    forbidden = HUMAN_CONTROLLED_FIELDS.intersection(payload)
    if forbidden:
        raise ValueError(
            "AI output cannot directly set human/master-controlled fields: "
            + ", ".join(sorted(forbidden))
        )


def build_pending_evidence_record(
    *,
    evidence_id: str,
    extraction: DocumentExtraction,
    field: ExtractedField,
    private_storage_uri: str,
) -> EvidenceRecord:
    """Create a traceable PENDING evidence row without approving the claim."""
    extraction.validate_integrity()
    if not field.has_traceable_evidence:
        raise ValueError("page_or_section and verbatim_value are required for evidence")
    if not extraction.supplier_id or not extraction.supplier_sku:
        raise ValueError("supplier_id and supplier_sku must be resolved before evidence linkage")
    if not private_storage_uri.strip():
        raise ValueError("private_storage_uri is required; public file links are not accepted")
    return EvidenceRecord(
        evidence_id=evidence_id,
        internal_sku=extraction.internal_sku,
        supplier_id=extraction.supplier_id,
        supplier_sku=extraction.supplier_sku,
        evidence_type=extraction.evidence_type,
        document_title=extraction.document_title,
        document_number=extraction.document_number,
        document_version=extraction.document_version,
        issue_date=extraction.issue_date,
        expiry_date=extraction.expiry_date,
        page_or_section=field.page_or_section or "",
        field_supported=field.field_supported,
        verbatim_value=field.verbatim_value,
        source_file_name=extraction.source_file_name,
        private_storage_uri=private_storage_uri,
        file_sha256=extraction.file_sha256.lower(),
        review_status=EvidenceReviewStatus.PENDING,
    )
