"""Role-gated, bounded PDF preview; no persistence or external inference."""
from dataclasses import asdict
from pathlib import PurePath
import asyncio
from fastapi import Depends, HTTPException, Request, Response
from starlette.concurrency import run_in_threadpool
from .pdf_ingestion import extract_pdf_bytes, PDFIngestionError, PDFDependencyError, OCRUnavailableError
from .rule_extractor import extract_rule_candidates

MAX_BYTES = 5 * 1024 * 1024
MAX_PAGES = 25
MAX_TEXT = 150_000

def no_hosted_ocr(page):
    raise OCRUnavailableError("OCR lokal belum diaktifkan pada staging ini; unggah PDF dengan lapisan teks.")

def analyze_pdf(raw, filename):
    pdf = extract_pdf_bytes(raw, source_file_name=filename, ocr_engine=no_hosted_ocr,
                            max_file_bytes=MAX_BYTES, max_pages=MAX_PAGES)
    if sum(len(p.text) for p in pdf.pages) > MAX_TEXT:
        raise PDFIngestionError("PDF text exceeds preview limit")
    result = extract_rule_candidates(pdf)
    return {
        "source_file_name": pdf.source_file_name, "source_sha256": pdf.file_sha256,
        "document_type": result.classification.evidence_type.value if result.classification.evidence_type else "UNKNOWN",
        "classification_abstained": result.classification.abstained,
        "page_count": pdf.page_count, "text_layer_pages": pdf.text_layer_page_count,
        "pages_needing_review": pdf.pages_needing_review, "warnings": pdf.warnings,
        "metadata": [asdict(x) for x in result.metadata_evidence],
        "fields": [asdict(x) for x in result.fields],
        "method": "C1_RULE_BASELINE", "persisted": False,
        "technical_approval": False, "external_llm_used": False,
    }

def mount_pdf_preview(app, permit):
    gate = asyncio.Semaphore(1)

    @app.post("/v1/research/supplier-documents/pdf-preview")
    async def preview_pdf(request: Request, response: Response,
                          filename: str = "supplier.pdf",
                          user=Depends(permit("admin", "manager", "technical"))):
        response.headers["Cache-Control"] = "no-store"
        if request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/pdf":
            raise HTTPException(415, "Expected application/pdf")
        if len(filename) > 200 or not filename.lower().endswith(".pdf"):
            raise HTTPException(422, "Invalid PDF filename")
        filename = PurePath(filename.replace("\\", "/")).name
        if gate.locked():
            raise HTTPException(429, "Another document is being processed")
        async with gate:
            raw = bytearray()
            async for chunk in request.stream():
                if len(raw) + len(chunk) > MAX_BYTES:
                    raise HTTPException(413, "PDF exceeds 5 MiB")
                raw.extend(chunk)
            try:
                return await run_in_threadpool(analyze_pdf, bytes(raw), filename)
            except PDFIngestionError:
                raise HTTPException(422, "PDF tidak dapat diproses atau melampaui batas preview") from None
            except PDFDependencyError:
                raise HTTPException(503, "PDF runtime unavailable") from None
            except Exception:
                raise HTTPException(422, "PDF preview failed") from None
