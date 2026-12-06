"""Privacy-preserving run manifests for reproducible document experiments."""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from typing import Any

from .pipeline import DocumentPipelineResult
from .pdf_ingestion import PDFExtractionResult


def build_run_manifest(
    pdf: PDFExtractionResult,
    result: DocumentPipelineResult,
    *,
    run_id: str,
    dataset_version: str,
    split: str,
    code_commit: str,
    prompt_version: str | None = None,
) -> dict[str, Any]:
    """Build metadata-only provenance; never include source text or field values."""
    if not run_id.strip():
        raise ValueError("run_id is required")
    if not dataset_version.strip():
        raise ValueError("dataset_version is required")
    if split not in {"train", "development", "locked_test", "exploratory"}:
        raise ValueError("split must identify the evaluation role")
    if not code_commit.strip():
        raise ValueError("code_commit is required")
    if result.file_sha256 != pdf.file_sha256:
        raise ValueError("pipeline result and PDF extraction hashes do not match")

    finding_counts = Counter(item.validation.finding.value for item in result.fields)
    return {
        "manifest_schema_version": 1,
        "run_id": run_id,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "method": result.method,
        "source_sha256": pdf.file_sha256,
        "dataset_version": dataset_version,
        "evaluation_split": split,
        "code_commit": code_commit,
        "prompt_version": prompt_version,
        "document_type": result.evidence_type.value if result.evidence_type else "UNKNOWN",
        "model_version": result.model_version,
        "page_count": pdf.page_count,
        "pdf_text_pages": pdf.text_layer_page_count,
        "ocr_pages": pdf.ocr_page_count,
        "extracted_field_count": len(result.fields),
        "finding_counts": dict(sorted(finding_counts.items())),
        "conflict_count": len(result.conflicts),
        "warning_count": len(result.warnings),
        "contains_source_text": False,
        "contains_extracted_values": False,
    }


def manifest_fingerprint(manifest: dict[str, Any]) -> str:
    """Hash a canonical JSON representation of the run manifest."""
    payload = json.dumps(
        manifest,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return sha256(payload).hexdigest()


def write_run_manifest(path: str | Path, manifest: dict[str, Any]) -> str:
    """Write a metadata-only manifest to a caller-selected private location."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return manifest_fingerprint(manifest)
