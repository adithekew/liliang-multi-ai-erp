"""Paired, private experiment execution without gold labels or automatic approvals.

C1: rules. C2: schema- and quote-validated LLM extraction.
C3: deterministic advisory checks on the exact same C2 extraction.
No external provider is selected automatically. Results contain confidential
values and must stay in authorized private storage.
"""
from dataclasses import asdict
from datetime import date
from hashlib import sha256
from time import perf_counter
import json
import re

from .claim_benchmark import exact_value
from .llm_extractor import StructuredJSONProvider, extract_with_llm
from .pdf_ingestion import PDFExtractionResult
from .rule_extractor import extract_rule_candidates
from .schema import CandidateFinding
from .technical_validation import (
    build_validation_context, validate_candidate_evidence,
)


def fingerprint(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                             separators=(",", ":")).encode("utf-8")).hexdigest()


def paired_extraction(pdf: PDFExtractionResult, *, provider: StructuredJSONProvider,
                      run_id: str, dataset_version: str, code_commit: str,
                      split: str, as_of_date: date, expected_supplier_sku: str | None,
                      supplier_mapping_ref: str | None):
    """Use one PDF representation and one LLM call; return private run evidence.

    expected_supplier_sku must be sourced from independently approved master
    data, not inferred from the document or test labels. A mapping reference
    is a caller-supplied provenance identifier, not proof of approval.
    """
    if not run_id.strip() or not dataset_version.strip():
        raise ValueError("Run and dataset identifiers required")
    if not re.fullmatch(r"[0-9a-f]{40}", code_commit):
        raise ValueError("Full Git commit SHA required")
    if split not in {"development", "locked_test", "exploratory"}:
        raise ValueError("Explicit evaluation split required")
    if not provider or not getattr(provider, "model_version", ""):
        raise ValueError("Explicit model provider and version required")
    if not isinstance(as_of_date, date):
        raise ValueError("Explicit assessment date required")
    if expected_supplier_sku and not (supplier_mapping_ref or "").strip():
        raise ValueError("Expected SKU requires an approved mapping reference")
    if not pdf.pages or any(p.warning or not p.text.strip() for p in pdf.pages):
        raise ValueError("Incomplete preprocessing: record failure separately, do not silently drop pages")

    started = perf_counter()
    rules = extract_rule_candidates(pdf)
    c1 = {"document_type": rules.classification.evidence_type.value if rules.classification.evidence_type else None,
          "fields": [asdict(f) for f in rules.fields],
          "metadata": [asdict(m) for m in rules.metadata_evidence]}
    c1_ms = (perf_counter() - started) * 1000

    started = perf_counter()
    llm = extract_with_llm(pdf, provider=provider, run_id=run_id)
    c2 = {"document_type": llm.evidence_type.value if llm.evidence_type else None,
          "fields": [asdict(f) for f in llm.fields],
          "metadata": [asdict(m) for m in llm.metadata_evidence]}
    c2_ms = (perf_counter() - started) * 1000
    c2_hash = fingerprint(c2)

    started = perf_counter()
    metadata = llm.metadata_evidence
    relevant = {"supplier_sku_candidate", "expiry_date", "analysis_date", "lot_number"}
    conflicts = any(len({exact_value(m.raw_value) for m in metadata
                         if m.metadata_field == key}) > 1 for key in relevant)
    ambiguous_dates = any(m.metadata_field in {"expiry_date", "analysis_date"} and
                          not _strict_date(m.raw_value) for m in metadata)
    context = build_validation_context(
        evidence_type=llm.evidence_type, expected_supplier_sku=expected_supplier_sku,
        metadata_evidence=metadata, as_of_date=as_of_date,
    ) if llm.evidence_type else None
    findings = []
    # Same field index and same extracted value, never regenerated or normalized.
    for index, field in enumerate(llm.fields):
        unavailable = exact_value(field.raw_value).casefold().rstrip(".") in {
            "data tidak tersedia", "tidak tersedia", "not available", "no data available"}
        if unavailable or field.context == "MISSING_EVIDENCE":
            finding, reason = "MISSING_EVIDENCE", "Source indicates missing information"
        elif context is None or conflicts or ambiguous_dates:
            finding, reason = "NEEDS_HUMAN_REVIEW", "Unknown type, conflicting metadata or ambiguous date"
        elif not expected_supplier_sku:
            finding, reason = "NEEDS_HUMAN_REVIEW", "Approved supplier mapping not supplied"
        else:
            check = validate_candidate_evidence(field, context)
            finding, reason = check.finding.value, check.reason
        findings.append({"field_index": index, "finding": finding, "reason": reason})
    # Conflicts in comparable same-field values are conservative review signals.
    groups = {}
    for index, field in enumerate(llm.fields):
        key = (field.field_supported, field.context, field.unit)
        groups.setdefault(key, []).append(index)
    for indices in groups.values():
        if len({exact_value(llm.fields[i].raw_value) for i in indices}) > 1:
            for i in indices:
                if findings[i]["finding"] == CandidateFinding.SUPPORTED_CANDIDATE.value:
                    findings[i].update(finding="NEEDS_HUMAN_REVIEW",
                                       reason="Multiple distinct values for same field/context/unit")
    c3_ms = (perf_counter() - started) * 1000
    return {
        "run_id": run_id, "dataset_version": dataset_version, "split": split,
        "code_commit": code_commit, "source_sha256": pdf.file_sha256,
        "preprocessed_sha256": fingerprint([asdict(p) for p in pdf.pages]),
        "as_of_date": as_of_date.isoformat(), "supplier_mapping_ref": supplier_mapping_ref,
        "model_version": llm.model_version, "C1": c1, "C2": c2,
        "C3": {"input_c2_sha256": c2_hash, "findings": findings},
        "timing_ms": {"C1_extraction": c1_ms, "C2_extraction": c2_ms,
                      "C3_incremental_validation": c3_ms, "C3_total_excluding_preprocessing": c2_ms+c3_ms},
        "technical_approval": False, "metrics": None,
        "contains_private_extracted_values": True,
    }


def _strict_date(value):
    try:
        return date.fromisoformat(value).isoformat() == value
    except (TypeError, ValueError):
        return False
