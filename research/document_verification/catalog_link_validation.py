"""Advisory C3 checks against an owner-reviewed catalog, not supplier certification."""
from collections import Counter
from datetime import date
from .schema import DocumentMetadataClaim, ExtractedField, EvidenceType
from .technical_validation import build_validation_context, validate_candidate_evidence
from .claim_benchmark import exact_value

def assess_catalog_link(snapshot, catalog, product_code, as_of_date):
    if not snapshot.get("persisted") or not catalog.get("owner_review", {}).get("recorded_in_erp"):
        raise ValueError("Saved PDF and owner-reviewed catalog required")
    matches = [r for r in catalog["rows"] if r["product_code"] == product_code
               and r["review_status"] == "OWNER_REVIEWED"]
    if len(matches) != 1:
        raise ValueError("Select one unique reviewed product code")
    reference = matches[0]
    meta = tuple(DocumentMetadataClaim(**m) for m in snapshot["metadata"])
    fields = tuple(ExtractedField(**f) for f in snapshot["fields"])
    codes = {exact_value(m.raw_value) for m in meta
             if m.metadata_field == "supplier_sku_candidate" and m.has_traceable_evidence}
    if len(codes) > 1:
        identity = "AMBIGUOUS_CODE"
    elif not codes:
        identity = "CODE_NOT_FOUND"
    elif next(iter(codes)) != exact_value(product_code):
        identity = "CODE_MISMATCH"
    else:
        identity = "CODE_MATCH_ONLY"
    # The catalog excerpt does not establish an approved supplier-to-SKU mapping.
    # Even an exact product code must not be treated as proof of supplier identity.
    findings = []
    try:
        kind = EvidenceType(snapshot["document_type"])
    except ValueError:
        kind = None
    conflicting_metadata = any(
        len({exact_value(m.raw_value) for m in meta if m.metadata_field == key}) > 1
        for key in ("supplier_sku_candidate","expiry_date","lot_number","analysis_date"))
    # Numeric dates without an established locale cannot be safely interpreted.
    ambiguous_dates = any(
        m.metadata_field in {"expiry_date","analysis_date"} and
        not _iso_date(m.raw_value) for m in meta)
    context = build_validation_context(evidence_type=kind, expected_supplier_sku=product_code,
        metadata_evidence=meta, as_of_date=as_of_date) if kind else None
    for index, field in enumerate(fields):
        if field.context == "MISSING_EVIDENCE":
            finding, reason = "MISSING_EVIDENCE", "Source explicitly states data unavailable"
        elif identity != "CODE_MATCH_ONLY":
            finding, reason = "NEEDS_HUMAN_REVIEW", "Catalog code linkage is missing, ambiguous or differs"
        elif not context or conflicting_metadata or ambiguous_dates:
            finding, reason = "NEEDS_HUMAN_REVIEW", "Document type, metadata conflict or date format requires confirmation"
        else:
            check = validate_candidate_evidence(field, context)
            finding, reason = check.finding.value, check.reason
            if finding == "SUPPORTED_CANDIDATE":
                finding = "NEEDS_HUMAN_REVIEW"
                reason = "Basic checks passed; approved supplier identity and field semantics remain unconfirmed"
        findings.append({"field_index":index,"field":field.field_supported,
                         "finding":finding,"reason":reason,"page":field.page_or_section})
    return {"method":"C1_PLUS_C3_CATALOG_LINK_PREVIEW",
            "source_sha256":snapshot["source_sha256"],
            "catalog_sha256":catalog["source_sha256"],"product_code":product_code,
            "product_name":reference["product_name"],"identity_check":identity,
            "supplier_identity_verified":False,"technical_approval":False,
            "as_of_date":as_of_date.isoformat(),"findings":findings,
            "finding_counts":dict(Counter(f["finding"] for f in findings)),
            "persisted":False,"research_result":False}

def _iso_date(value):
    try:
        return date.fromisoformat(value).isoformat() == value
    except (ValueError, TypeError):
        return False
