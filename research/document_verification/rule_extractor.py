"""Conservative C1 extraction using labelled lines and source-preserving rules."""
from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Mapping

from .document_classifier import DocumentTypeClassification, classify_document_type
from .pdf_ingestion import PDFExtractionResult
from .schema import DocumentExtraction, DocumentMetadataClaim, EvidenceType, ExtractedField


# Only explicit labels are accepted. Values are not translated, converted, or
# inferred. Add aliases only after reviewing real supplier-document examples.
FIELD_ALIASES: dict[str, tuple[str, ...]] = {
    "product_name_official": ("product name", "material name", "trade name"),
    "manufacturer_name": ("manufacturer name", "manufacturer", "manufactured by"),
    "manufacturer_product_name": ("manufacturer product name", "manufacturer's product name"),
    "product_grade": ("product grade", "quality grade", "grade"),
    "physical_form": ("physical form", "physical state", "form"),
    "intended_application": ("intended application", "recommended application", "application"),
    "product_description_verbatim": ("product description", "description"),
    "composition_ingredient": ("composition", "ingredient", "ingredients", "chemical name"),
    "composition_cas": ("cas number", "cas no", "cas registry number"),
    "composition_percentage": ("composition percentage", "assay", "purity"),
    "color": ("colour", "color"),
    "odor": ("odour", "odor"),
    "appearance": ("appearance"),
    "solubility": ("solubility"),
    "ph_value": ("ph specification", "ph result", "ph limit", "ph value", "ph"),
    "density_value": ("density",),
    "specific_gravity": ("specific gravity",),
    "melting_point_c": ("melting point",),
    "boiling_point_c": ("boiling point",),
    "flash_point_c": ("flash point",),
    "moisture_pct": ("moisture content", "moisture", "water content"),
    "shelf_life_months": ("shelf life", "shelf-life"),
    "storage_conditions": ("storage conditions", "storage"),
    "country_of_origin": ("country of origin", "origin country"),
    "allergen_status": ("allergen status", "allergen declaration", "allergen statement"),
    "gmo_status": ("gmo status", "gmo declaration", "non-gmo statement"),
    "halal_status": ("halal status", "halal declaration", "halal certification"),
    "halal_certificate_id": ("halal certificate number", "halal certificate no"),
    "kosher_status": ("kosher status", "kosher declaration"),
    "food_grade_status": ("food grade", "food-grade"),
    "pharma_grade_status": ("pharma grade", "pharmaceutical grade"),
    "regulatory_standard": ("regulatory standard", "standard", "complies with"),
    "packaging_size": ("packaging size", "package size", "net weight"),
    "packaging_unit": ("packaging unit",),
    "moq": ("minimum order quantity", "moq"),
    "lead_time_days": ("lead time", "delivery lead time"),
}

METADATA_ALIASES: dict[str, tuple[str, ...]] = {
    "document_number": ("document number", "document no", "doc no", "report no", "certificate no", "reference no"),
    "document_version": ("document version", "version", "revision", "rev"),
    "issue_date": ("issue date", "date of issue", "issued date"),
    "expiry_date": ("expiry date", "expiration date", "valid until", "valid through"),
    "lot_number": ("lot number", "lot no", "batch number", "batch no"),
    "analysis_date": ("date of analysis", "analysis date", "test date"),
    "supplier_sku_candidate": ("supplier sku", "supplier item code", "supplier product code", "item code", "material code"),
}

# pH commonly appears as "pH 5.4" without a colon. Other fields require a
# clear separator (colon, equals, tab, or at least two spaces).
PH_PATTERN = re.compile(
    r"^\s*(?P<label>pH(?:\s+value)?)\s*(?::|=)?\s+(?P<value>.+?)\s*$",
    re.IGNORECASE,
)


@dataclass(frozen=True, slots=True)
class RuleExtractionResult:
    source_file_name: str
    file_sha256: str
    classification: DocumentTypeClassification
    fields: tuple[ExtractedField, ...]
    metadata: Mapping[str, str]
    metadata_evidence: tuple[DocumentMetadataClaim, ...]
    page_count: int
    extraction_method: str = "C1_RULE_BASELINE"

    def to_document_extraction(
        self,
        *,
        supplier_id: str,
        supplier_sku: str,
        internal_sku: str | None = None,
    ) -> DocumentExtraction:
        """Attach only IDs resolved from approved master data by the caller."""
        if self.classification.evidence_type is None:
            raise ValueError("Document type is ambiguous; Technical must classify it first")
        if not supplier_id.strip() or not supplier_sku.strip():
            raise ValueError("Approved supplier_id and supplier_sku mapping is required")
        return DocumentExtraction(
            source_file_name=self.source_file_name,
            file_sha256=self.file_sha256,
            evidence_type=self.classification.evidence_type,
            supplier_id=supplier_id,
            supplier_sku=supplier_sku,
            internal_sku=internal_sku,
            document_title=None,
            document_number=self.metadata.get("document_number"),
            document_version=self.metadata.get("document_version"),
            issue_date=self.metadata.get("issue_date"),
            expiry_date=self.metadata.get("expiry_date"),
            fields=self.fields,
            extraction_method=self.extraction_method,
            model_version=None,
            run_id=None,
        )


def _line_value(line: str, aliases: tuple[str, ...]) -> tuple[str, str] | None:
    for alias in sorted(aliases, key=len, reverse=True):
        escaped = re.escape(alias)
        pattern = re.compile(
            rf"^\s*(?P<label>{escaped})\s*(?::|=|\t+|\s{{2,}})\s*(?P<value>.+?)\s*$",
            re.IGNORECASE,
        )
        match = pattern.match(line)
        if match:
            return match.group("label"), match.group("value")
    return None


def _context_for(label: str, line: str) -> str:
    combined = f"{label} {line}".casefold()
    if any(term in combined for term in ("specification", "limit", "acceptance range", "range")):
        return "SPECIFICATION_LIMIT"
    if any(term in combined for term in ("typical", "nominal")):
        return "TYPICAL_VALUE"
    if any(term in combined for term in ("result", "tested", "analysis", "measured")):
        return "MEASURED_RESULT"
    return "DOCUMENT_STATEMENT"


def extract_rule_candidates(
    pdf: PDFExtractionResult,
    *,
    minimum_classification_score: int = 2,
) -> RuleExtractionResult:
    """Run C1 over page text; return evidence candidates, not approved catalog data."""
    classification = classify_document_type(
        pdf.combined_text,
        minimum_score=minimum_classification_score,
    )
    fields: list[ExtractedField] = []
    metadata: dict[str, str] = {}
    metadata_evidence: list[DocumentMetadataClaim] = []

    for page in pdf.pages:
        if not page.text.strip():
            continue
        for raw_line in page.text.splitlines():
            line = raw_line.strip()
            if not line:
                continue

            matched_field = False
            for field_name, aliases in FIELD_ALIASES.items():
                result = _line_value(line, aliases)
                if result is None and field_name == "ph_value":
                    match = PH_PATTERN.match(line)
                    if match:
                        result = (match.group("label"), match.group("value"))
                if result is None:
                    continue
                label, value = result
                if not value.strip():
                    continue
                fields.append(
                    ExtractedField(
                        field_supported=field_name,
                        raw_value=value.strip(),
                        verbatim_value=line,
                        page_or_section=f"Page {page.page_number}",
                        context=_context_for(label, line),
                        extraction_method="RULE",
                    )
                )
                matched_field = True
                break

            # Metadata is retained separately from catalog fields. In particular,
            # supplier_sku_candidate is never promoted to a master-data mapping.
            for metadata_name, aliases in METADATA_ALIASES.items():
                result = _line_value(line, aliases)
                if result is not None and result[1].strip():
                    metadata.setdefault(metadata_name, result[1].strip())
                    metadata_evidence.append(
                        DocumentMetadataClaim(
                            metadata_field=metadata_name,
                            raw_value=result[1].strip(),
                            verbatim_value=line,
                            page_or_section=f"Page {page.page_number}",
                            extraction_method="RULE",
                        )
                    )

            if not matched_field:
                continue

    return RuleExtractionResult(
        source_file_name=pdf.source_file_name,
        file_sha256=pdf.file_sha256,
        classification=classification,
        fields=tuple(fields),
        metadata=metadata,
        metadata_evidence=tuple(metadata_evidence),
        page_count=pdf.page_count,
    )
