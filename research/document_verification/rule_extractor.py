"""Conservative C1 extraction using labelled lines and source-preserving rules."""
from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Mapping

from .document_classifier import DocumentTypeClassification, classify_document_type
from .pdf_ingestion import PDFExtractionResult
from .schema import DocumentExtraction, DocumentMetadataClaim, ExtractedField


FIELD_ALIASES: dict[str, tuple[str, ...]] = {
    "supplier_name": ("supplier name", "nama pemasok", "perusahaan"),
    "product_name_official": ("product name", "nama produk", "material name", "trade name"),
    "manufacturer_name": ("manufacturer name", "nama produsen", "manufacturer", "manufactured by"),
    "manufacturer_product_name": ("manufacturer product name", "nama produk produsen", "manufacturer's product name"),
    "product_grade": ("product grade", "quality grade", "grade"),
    "physical_form": ("physical form", "bentuk fisik", "physical state", "form"),
    "intended_application": ("intended application", "penggunaan yang relevan", "penggunaan yang teridentifikasi", "recommended application", "application"),
    "product_description_verbatim": ("product description", "deskripsi produk", "description"),
    "composition_ingredient": ("composition", "komposisi bahan", "nama bahan", "ingredient", "ingredients", "chemical name"),
    "composition_cas": ("cas number", "nomor cas", "cas no", "cas registry number"),
    "composition_percentage": ("composition percentage", "assay", "purity"),
    "color": ("colour", "color", "warna"),
    "odor": ("odour", "odor", "bau"),
    "appearance": ("appearance", "tampilan"),
    "solubility": ("solubility", "kelarutan"),
    "ph_value": ("ph specification", "ph result", "ph limit", "nilai ph", "ph value", "ph"),
    "density_value": ("density", "densitas"),
    "specific_gravity": ("specific gravity", "berat jenis"),
    "melting_point_c": ("melting point", "titik leleh"),
    "boiling_point_c": ("boiling point", "titik didih"),
    "flash_point_c": ("flash point", "titik nyala"),
    "moisture_pct": ("moisture content", "kadar air", "moisture", "water content"),
    "shelf_life_months": ("shelf life", "umur simpan", "shelf-life"),
    "storage_conditions": ("storage conditions", "kondisi penyimpanan", "storage"),
    "country_of_origin": ("country of origin", "negara asal", "origin country"),
    "allergen_status": ("allergen status", "status alergen", "allergen declaration", "allergen statement"),
    "gmo_status": ("gmo status", "status gmo", "gmo declaration", "non-gmo statement"),
    "halal_status": ("halal status", "status halal", "halal declaration", "halal certification"),
    "halal_certificate_id": ("halal certificate number", "halal certificate no", "nomor sertifikat halal"),
    "kosher_status": ("kosher status", "status kosher", "kosher declaration"),
    "food_grade_status": ("food grade", "food-grade"),
    "pharma_grade_status": ("pharma grade", "pharmaceutical grade"),
    "regulatory_standard": ("regulatory standard", "standard", "complies with"),
    "packaging_size": ("packaging size", "ukuran kemasan", "package size", "net weight"),
    "packaging_unit": ("packaging unit",),
    "moq": ("minimum order quantity", "kuantitas pemesanan minimum", "moq"),
    "lead_time_days": ("lead time", "waktu tunggu", "delivery lead time"),
}

METADATA_ALIASES: dict[str, tuple[str, ...]] = {
    "document_number": ("document number", "nomor dokumen", "document no", "doc no", "report no", "certificate no", "reference no"),
    "document_version": ("document version", "versi dokumen", "version", "revision", "rev"),
    "revision_date": (),
    "print_date": (),
    "issue_date": ("issue date", "tanggal terbit", "date of issue", "issued date"),
    "expiry_date": ("expiry date", "tanggal kedaluwarsa", "expiration date", "valid until", "valid through"),
    "lot_number": ("lot number", "nomor lot", "lot no", "nomor batch", "batch number", "batch no"),
    "analysis_date": ("date of analysis", "tanggal analisis", "analysis date", "test date"),
    "supplier_sku_candidate": ("supplier sku", "kode sku pemasok", "supplier item code", "supplier product code", "item code", "material code"),
    "product_name_candidate": ("nama produk", "product name"),
    "supplier_name_candidate": ("nama pemasok", "supplier name", "perusahaan", "supplier"),
    "brand_candidate": ("merek", "brand"),
    "manufacturer_product_code_candidate": ("nomor produk", "product number", "manufacturer product code", "kode produk produsen"),
}

SPECIAL_METADATA_PATTERNS = {
    "document_version": re.compile(r"^\s*(?:versi|version)\s*:?[ \t]+(?P<value>.+?)\s*$", re.IGNORECASE),
    "revision_date": re.compile(r"^\s*(?:revisi tanggal|tanggal revisi)\s*:?[ \t]+(?P<value>.+?)\s*$", re.IGNORECASE),
    "print_date": re.compile(r"^\s*(?:tanggal cetak|print date)\s*:?[ \t]+(?P<value>.+?)\s*$", re.IGNORECASE),
}
DOCUMENT_TITLE_CUES = {
    "lembar data keselamatan",
    "lembar data keselamatan bahan",
    "safety data sheet",
    "material safety data sheet",
    "msds",
}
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
            document_title=self.metadata.get("document_title_candidate"),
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
        pattern = re.compile(
            rf"^\s*(?P<label>{re.escape(alias)})\s*(?::|=|\t+|\s{{2,}})\s*(?P<value>.+?)\s*$",
            re.IGNORECASE,
        )
        match = pattern.match(line)
        if match:
            return match.group("label"), match.group("value")
    return None


def _standalone_label_value(
    lines: list[str],
    line_index: int,
    aliases: tuple[str, ...],
) -> tuple[str, str] | None:
    current = lines[line_index].strip().rstrip(":").strip().casefold()
    if current not in {alias.casefold() for alias in aliases}:
        return None
    for next_index in range(line_index + 1, len(lines)):
        candidate = lines[next_index].strip()
        if candidate:
            return lines[line_index].strip(), candidate
    return None


def _context_for(label: str, line: str) -> str:
    combined = f"{label} {line}".casefold()
    if any(term in combined for term in ("specification", "limit", "acceptance range", "range")):
        return "SPECIFICATION_LIMIT"
    if any(term in combined for term in ("typical", "nominal")):
        return "TYPICAL_VALUE"
    if any(term in combined for term in ("result", "tested", "analysis", "measured", "hasil")):
        return "MEASURED_RESULT"
    return "DOCUMENT_STATEMENT"


def _clean_value(value: str) -> str:
    return value.strip().lstrip(":").strip()


def _next_nonempty_line(lines: list[str], start_index: int) -> tuple[int, str] | None:
    for index in range(start_index, len(lines)):
        value = lines[index].strip()
        if value:
            return index, value
    return None


def extract_rule_candidates(
    pdf: PDFExtractionResult,
    *,
    minimum_classification_score: int = 2,
) -> RuleExtractionResult:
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
        lines = page.text.splitlines()
        for line_index, raw_line in enumerate(lines):
            line = raw_line.strip()
            if not line:
                continue

            if line.casefold().rstrip(":").strip() in DOCUMENT_TITLE_CUES and line_index < 30:
                metadata.setdefault("document_title_candidate", line)
                metadata_evidence.append(
                    DocumentMetadataClaim(
                        metadata_field="document_title_candidate",
                        raw_value=line,
                        verbatim_value=line,
                        page_or_section=f"Page {page.page_number}",
                        extraction_method="RULE",
                    )
                )

            for field_name, aliases in FIELD_ALIASES.items():
                result = _line_value(line, aliases)
                if result is None:
                    result = _standalone_label_value(lines, line_index, aliases)
                if result is None and field_name == "ph_value":
                    match = PH_PATTERN.match(line)
                    if match:
                        result = (match.group("label"), match.group("value"))
                if result is None or not result[1].strip():
                    continue

                label, source_value = result
                raw_value = _clean_value(source_value)
                verbatim = line
                if result[0] == line:
                    verbatim = f"{line}\n{source_value.strip()}"
                    continuation = _next_nonempty_line(lines, line_index + 2)
                    if continuation is not None:
                        _, continuation_text = continuation
                        if (
                            (field_name == "product_name_official" and raw_value.casefold().endswith(("with", "and", "of")))
                            or field_name in {"storage_conditions", "intended_application"}
                        ):
                            raw_value = f"{raw_value} {continuation_text}".strip()
                            verbatim = f"{verbatim}\n{continuation_text}"

                unavailable = raw_value.casefold().strip().rstrip(".") in {
                    "data tidak tersedia",
                    "tidak tersedia",
                    "not available",
                    "no data available",
                }
                fields.append(
                    ExtractedField(
                        field_supported=field_name,
                        raw_value=raw_value,
                        verbatim_value=verbatim,
                        page_or_section=f"Page {page.page_number}",
                        context="MISSING_EVIDENCE" if unavailable else _context_for(label, verbatim),
                        extraction_method="RULE",
                        warnings=("Source explicitly states that data is unavailable",) if unavailable else (),
                    )
                )
                break

            for metadata_name, aliases in METADATA_ALIASES.items():
                result = _line_value(line, aliases)
                if result is None:
                    result = _standalone_label_value(lines, line_index, aliases)
                if result is None and metadata_name in SPECIAL_METADATA_PATTERNS:
                    special_match = SPECIAL_METADATA_PATTERNS[metadata_name].match(line)
                    if special_match:
                        result = (metadata_name, special_match.group("value"))
                if result is None or not result[1].strip():
                    continue

                source_value = result[1].strip()
                metadata_value = _clean_value(source_value)
                verbatim = line
                if result[0] == line:
                    verbatim = f"{line}\n{source_value}"
                    if metadata_name == "product_name_candidate" and metadata_value.casefold().endswith(("with", "and", "of")):
                        continuation = _next_nonempty_line(lines, line_index + 2)
                        if continuation is not None:
                            _, continuation_text = continuation
                            metadata_value = f"{metadata_value} {continuation_text}".strip()
                            verbatim = f"{verbatim}\n{continuation_text}"

                metadata.setdefault(metadata_name, metadata_value)
                metadata_evidence.append(
                    DocumentMetadataClaim(
                        metadata_field=metadata_name,
                        raw_value=metadata_value,
                        verbatim_value=verbatim,
                        page_or_section=f"Page {page.page_number}",
                        extraction_method="RULE",
                    )
                )

    return RuleExtractionResult(
        source_file_name=pdf.source_file_name,
        file_sha256=pdf.file_sha256,
        classification=classification,
        fields=tuple(fields),
        metadata=metadata,
        metadata_evidence=tuple(metadata_evidence),
        page_count=pdf.page_count,
    )
