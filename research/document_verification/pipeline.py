"""Orchestration for comparable C1/C2 extraction and C3 evidence checks."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Sequence

from .llm_extractor import LLMExtractionResult, StructuredJSONProvider, extract_with_llm
from .pdf_ingestion import PDFExtractionResult
from .rule_extractor import RuleExtractionResult, extract_rule_candidates
from .schema import CandidateFinding, DocumentMetadataClaim, EvidenceType, ExtractedField
from .technical_validation import (
    CandidateClaim,
    ValidationFinding,
    build_validation_context,
    detect_candidate_conflicts,
    validate_candidate_evidence,
)


@dataclass(frozen=True, slots=True)
class FieldAssessment:
    field: ExtractedField
    validation: ValidationFinding


@dataclass(frozen=True, slots=True)
class DocumentPipelineResult:
    method: str
    source_file_name: str
    file_sha256: str
    evidence_type: EvidenceType | None
    fields: tuple[FieldAssessment, ...]
    conflicts: tuple[ValidationFinding, ...]
    warnings: tuple[str, ...]
    model_version: str | None = None


def _assess_fields(
    *,
    evidence_type: EvidenceType | None,
    fields: Sequence[ExtractedField],
    metadata_evidence: Sequence[DocumentMetadataClaim],
    expected_supplier_sku: str | None,
    as_of_date: date | None,
    certificate_scope_match: bool | None,
) -> tuple[FieldAssessment, ...]:
    assessments: list[FieldAssessment] = []
    for field in fields:
        if evidence_type is None:
            validation = ValidationFinding(
                CandidateFinding.NEEDS_HUMAN_REVIEW,
                "Document type classification abstained; Technical must classify the source",
                field.field_supported,
            )
        else:
            context = build_validation_context(
                evidence_type=evidence_type,
                expected_supplier_sku=expected_supplier_sku,
                metadata_evidence=metadata_evidence,
                as_of_date=as_of_date,
                certificate_scope_match=certificate_scope_match,
            )
            validation = validate_candidate_evidence(field, context)
        assessments.append(FieldAssessment(field=field, validation=validation))
    return tuple(assessments)


def _conflicts(
    *,
    fields: Sequence[ExtractedField],
    metadata_evidence: Sequence[DocumentMetadataClaim],
    source_document_id: str,
) -> tuple[ValidationFinding, ...]:
    sku_claim = next(
        (item for item in metadata_evidence if item.metadata_field == "supplier_sku_candidate"),
        None,
    )
    if sku_claim is None or not sku_claim.has_traceable_evidence:
        return ()
    claims = tuple(
        CandidateClaim(
            supplier_sku=sku_claim.raw_value,
            field=field,
            source_document_id=source_document_id,
        )
        for field in fields
    )
    return detect_candidate_conflicts(claims)


def run_c1_pipeline(
    pdf: PDFExtractionResult,
    *,
    expected_supplier_sku: str | None,
    as_of_date: date | None = None,
    certificate_scope_match: bool | None = None,
) -> tuple[RuleExtractionResult, DocumentPipelineResult]:
    """Run C1 extraction followed by the same deterministic C3 checks."""
    extraction = extract_rule_candidates(pdf)
    assessments = _assess_fields(
        evidence_type=extraction.classification.evidence_type,
        fields=extraction.fields,
        metadata_evidence=extraction.metadata_evidence,
        expected_supplier_sku=expected_supplier_sku,
        as_of_date=as_of_date,
        certificate_scope_match=certificate_scope_match,
    )
    result = DocumentPipelineResult(
        method="C1_RULE_BASELINE_PLUS_C3",
        source_file_name=pdf.source_file_name,
        file_sha256=pdf.file_sha256,
        evidence_type=extraction.classification.evidence_type,
        fields=assessments,
        conflicts=_conflicts(
            fields=extraction.fields,
            metadata_evidence=extraction.metadata_evidence,
            source_document_id=pdf.file_sha256,
        ),
        warnings=pdf.warnings,
    )
    return extraction, result


def run_c2_pipeline(
    pdf: PDFExtractionResult,
    *,
    expected_supplier_sku: str | None,
    provider: StructuredJSONProvider | None = None,
    run_id: str | None = None,
    as_of_date: date | None = None,
    certificate_scope_match: bool | None = None,
) -> tuple[LLMExtractionResult, DocumentPipelineResult]:
    """Run C2 structured extraction followed by the same deterministic C3 checks."""
    extraction = extract_with_llm(pdf, provider=provider, run_id=run_id)
    assessments = _assess_fields(
        evidence_type=extraction.evidence_type,
        fields=extraction.fields,
        metadata_evidence=extraction.metadata_evidence,
        expected_supplier_sku=expected_supplier_sku,
        as_of_date=as_of_date,
        certificate_scope_match=certificate_scope_match,
    )
    result = DocumentPipelineResult(
        method="C2_LLM_PLUS_C3",
        source_file_name=pdf.source_file_name,
        file_sha256=pdf.file_sha256,
        evidence_type=extraction.evidence_type,
        fields=assessments,
        conflicts=_conflicts(
            fields=extraction.fields,
            metadata_evidence=extraction.metadata_evidence,
            source_document_id=pdf.file_sha256,
        ),
        warnings=pdf.warnings,
        model_version=extraction.model_version,
    )
    return extraction, result
