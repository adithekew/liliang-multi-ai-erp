"""Deterministic C3 checks for candidate supplier evidence.

A SUPPORTED_CANDIDATE finding means only that the configured checks passed.
It is not an official Technical verification or certification decision.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime
from typing import Sequence
import unicodedata

from .schema import CandidateFinding, DocumentMetadataClaim, EvidenceType, ExtractedField
from .evaluation import canonical_value


def _identifier_key(value: str | None) -> str:
    """Preserve SKU case, punctuation and leading zeros; normalize whitespace only."""
    if value is None:
        return ""
    return " ".join(unicodedata.normalize("NFKC", value).split())


CERTIFICATE_TYPES = frozenset(
    {
        EvidenceType.HALAL_CERT,
        EvidenceType.ALLERGEN,
        EvidenceType.GMO,
        EvidenceType.REGULATORY,
    }
)
EXPIRY_REQUIRED_TYPES = frozenset({EvidenceType.HALAL_CERT})
CONTROLLED_CLAIM_FIELDS = frozenset(
    {
        "allergen_status",
        "gmo_status",
        "halal_status",
        "halal_certificate_id",
        "kosher_status",
        "food_grade_status",
        "pharma_grade_status",
        "regulatory_standard",
    }
)


@dataclass(frozen=True, slots=True)
class TechnicalValidationContext:
    evidence_type: EvidenceType
    expected_supplier_sku: str | None
    observed_supplier_sku: str | None
    supplier_sku_evidence: DocumentMetadataClaim | None = None
    as_of_date: date | None = None
    expiry_date: str | None = None
    expiry_date_evidence: DocumentMetadataClaim | None = None
    lot_number: str | None = None
    lot_number_evidence: DocumentMetadataClaim | None = None
    analysis_date: str | None = None
    analysis_date_evidence: DocumentMetadataClaim | None = None
    certificate_scope_match: bool | None = None


@dataclass(frozen=True, slots=True)
class ValidationFinding:
    finding: CandidateFinding
    reason: str
    field_supported: str | None = None
    blocking: bool = True


@dataclass(frozen=True, slots=True)
class CandidateClaim:
    supplier_sku: str
    field: ExtractedField
    source_document_id: str


def parse_document_date(value: str | None) -> date | None:
    """Parse only unambiguous, explicitly stated dates; do not guess locale."""
    if not value:
        return None
    value = value.strip()
    try:
        return date.fromisoformat(value)
    except ValueError:
        pass
    for pattern in ("%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d", "%d %B %Y", "%d %b %Y"):
        try:
            return datetime.strptime(value, pattern).date()
        except ValueError:
            continue
    return None


def build_validation_context(
    *,
    evidence_type: EvidenceType,
    expected_supplier_sku: str | None,
    metadata_evidence: Sequence[DocumentMetadataClaim],
    as_of_date: date | None = None,
    certificate_scope_match: bool | None = None,
) -> TechnicalValidationContext:
    """Build C3 context only from metadata claims that retain source locators."""
    by_name: dict[str, DocumentMetadataClaim] = {}
    for claim in metadata_evidence:
        by_name.setdefault(claim.metadata_field, claim)

    sku_claim = by_name.get("supplier_sku_candidate")
    expiry_claim = by_name.get("expiry_date")
    lot_claim = by_name.get("lot_number")
    analysis_claim = by_name.get("analysis_date")

    return TechnicalValidationContext(
        evidence_type=evidence_type,
        expected_supplier_sku=expected_supplier_sku,
        observed_supplier_sku=sku_claim.raw_value if sku_claim else None,
        supplier_sku_evidence=sku_claim,
        as_of_date=as_of_date,
        expiry_date=expiry_claim.raw_value if expiry_claim else None,
        expiry_date_evidence=expiry_claim,
        lot_number=lot_claim.raw_value if lot_claim else None,
        lot_number_evidence=lot_claim,
        analysis_date=analysis_claim.raw_value if analysis_claim else None,
        analysis_date_evidence=analysis_claim,
        certificate_scope_match=certificate_scope_match,
    )


def validate_candidate_evidence(
    field: ExtractedField,
    context: TechnicalValidationContext,
) -> ValidationFinding:
    """Check traceability, SKU scope, expiry, COA lot and certificate scope."""
    if field.context == "MISSING_EVIDENCE":
        return ValidationFinding(
            CandidateFinding.MISSING_EVIDENCE,
            "The source explicitly states that the field data is unavailable",
            field.field_supported,
        )

    if not field.has_traceable_evidence:
        return ValidationFinding(
            CandidateFinding.NEEDS_HUMAN_REVIEW,
            "Evidence is missing an exact quotation or page/section locator",
            field.field_supported,
        )

    if not context.expected_supplier_sku or not context.observed_supplier_sku:
        return ValidationFinding(
            CandidateFinding.NEEDS_HUMAN_REVIEW,
            "Supplier SKU could not be matched to an approved supplier catalog record",
            field.field_supported,
        )

    if not context.supplier_sku_evidence or not context.supplier_sku_evidence.has_traceable_evidence:
        return ValidationFinding(
            CandidateFinding.NEEDS_HUMAN_REVIEW,
            "Observed supplier SKU lacks its own page-level source quotation",
            field.field_supported,
        )
    if _identifier_key(context.observed_supplier_sku) != _identifier_key(context.supplier_sku_evidence.raw_value):
        return ValidationFinding(
            CandidateFinding.NEEDS_HUMAN_REVIEW,
            "Observed supplier SKU does not match the value in its cited source quotation",
            field.field_supported,
        )

    if _identifier_key(context.expected_supplier_sku) != _identifier_key(context.observed_supplier_sku):
        return ValidationFinding(
            CandidateFinding.SCOPE_MISMATCH_CANDIDATE,
            "Document supplier SKU differs from the approved supplier catalog SKU",
            field.field_supported,
        )

    if context.expiry_date:
        if not context.expiry_date_evidence or not context.expiry_date_evidence.has_traceable_evidence:
            return ValidationFinding(
                CandidateFinding.NEEDS_HUMAN_REVIEW,
                "Expiry date lacks its own page-level source quotation",
                field.field_supported,
            )
        if _identifier_key(context.expiry_date) != _identifier_key(context.expiry_date_evidence.raw_value):
            return ValidationFinding(
                CandidateFinding.NEEDS_HUMAN_REVIEW,
                "Expiry date does not match the value in its cited source quotation",
                field.field_supported,
            )
        expiry = parse_document_date(context.expiry_date)
        if expiry is None:
            return ValidationFinding(
                CandidateFinding.NEEDS_HUMAN_REVIEW,
                "Expiry date is present but could not be parsed unambiguously",
                field.field_supported,
            )
        if context.as_of_date is None:
            return ValidationFinding(
                CandidateFinding.NEEDS_HUMAN_REVIEW,
                "An explicit as-of date is required to assess document validity",
                field.field_supported,
            )
        if expiry < context.as_of_date:
            return ValidationFinding(
                CandidateFinding.EXPIRED_CANDIDATE,
                f"Document expiry date {expiry.isoformat()} is before the supplied as-of date",
                field.field_supported,
            )

    if context.evidence_type == EvidenceType.COA:
        if not context.lot_number or not context.analysis_date:
            return ValidationFinding(
                CandidateFinding.NEEDS_HUMAN_REVIEW,
                "COA evidence must be linked to an explicit lot number and analysis date",
                field.field_supported,
            )
        if (
            not context.lot_number_evidence
            or not context.lot_number_evidence.has_traceable_evidence
            or _identifier_key(context.lot_number) != _identifier_key(context.lot_number_evidence.raw_value)
        ):
            return ValidationFinding(
                CandidateFinding.NEEDS_HUMAN_REVIEW,
                "COA lot number lacks a matching page-level source quotation",
                field.field_supported,
            )
        if (
            not context.analysis_date_evidence
            or not context.analysis_date_evidence.has_traceable_evidence
            or _identifier_key(context.analysis_date) != _identifier_key(context.analysis_date_evidence.raw_value)
        ):
            return ValidationFinding(
                CandidateFinding.NEEDS_HUMAN_REVIEW,
                "COA analysis date lacks a matching page-level source quotation",
                field.field_supported,
            )
        if parse_document_date(context.analysis_date) is None:
            return ValidationFinding(
                CandidateFinding.NEEDS_HUMAN_REVIEW,
                "COA analysis date could not be parsed unambiguously",
                field.field_supported,
            )

    if context.evidence_type in EXPIRY_REQUIRED_TYPES:
        if not context.expiry_date:
            return ValidationFinding(
                CandidateFinding.NEEDS_HUMAN_REVIEW,
                "Certificate expiry/validity is not stated; its validity must be confirmed from the source",
                field.field_supported,
            )

    if context.evidence_type in CERTIFICATE_TYPES or field.field_supported in CONTROLLED_CLAIM_FIELDS:
        if context.certificate_scope_match is False:
            return ValidationFinding(
                CandidateFinding.SCOPE_MISMATCH_CANDIDATE,
                "Certificate or declaration scope does not cover the selected product/SKU",
                field.field_supported,
            )
        if context.certificate_scope_match is not True:
            return ValidationFinding(
                CandidateFinding.NEEDS_HUMAN_REVIEW,
                "Certificate/declaration scope requires Technical confirmation",
                field.field_supported,
            )

    return ValidationFinding(
        CandidateFinding.SUPPORTED_CANDIDATE,
        "Traceability and supplied scope checks passed; Technical approval is still required",
        field.field_supported,
        blocking=False,
    )


def detect_candidate_conflicts(
    claims: Sequence[CandidateClaim],
) -> tuple[ValidationFinding, ...]:
    """Flag differing values for the same SKU, field, context and unit.

    Different units are not converted or compared; the caller should route
    those pairs to human review rather than assuming equivalence.
    """
    groups: dict[tuple[str, str, str, str], list[CandidateClaim]] = defaultdict(list)
    for claim in claims:
        key = (
            _identifier_key(claim.supplier_sku),
            claim.field.field_supported,
            canonical_value(claim.field.context),
            canonical_value(claim.field.unit),
        )
        groups[key].append(claim)

    findings: list[ValidationFinding] = []
    for key, group in groups.items():
        distinct_values = {canonical_value(item.field.raw_value) for item in group if item.field.raw_value.strip()}
        if len(distinct_values) > 1:
            findings.append(
                ValidationFinding(
                    CandidateFinding.CONFLICT_CANDIDATE,
                    "Different source values were found for the same SKU, field, context and unit; compare the cited documents",
                    key[1],
                )
            )
    return tuple(findings)
