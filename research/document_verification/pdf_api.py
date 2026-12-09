"""Role-gated, bounded PDF preview; no persistence or external inference."""
from dataclasses import asdict
from datetime import date
from pydantic import BaseModel, Field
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

class CatalogLinkRequest(BaseModel):
    source_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    catalog_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    product_code: str = Field(min_length=1, max_length=200)
    as_of_date: date

def mount_pdf_preview(app, permit, get_db=None, audit=None):
    gate = asyncio.Semaphore(1)

    async def extract_request(request, filename):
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

    @app.post("/v1/research/supplier-documents/pdf-preview")
    async def preview_pdf(request: Request, response: Response,
                          filename: str = "supplier.pdf",
                          user=Depends(permit("admin", "manager", "technical"))):
        response.headers["Cache-Control"] = "no-store"
        return await extract_request(request, filename)

    if get_db is None or audit is None:
        return
    from .pdf_store import save_pdf_extraction, list_pdf_extractions, get_pdf_extraction

    @app.post("/v1/research/supplier-documents/pdf-save")
    async def save_pdf(request: Request, response: Response, source_hash: str,
                       filename: str = "supplier.pdf",
                       user=Depends(permit("admin", "manager", "technical")),
                       db=Depends(get_db)):
        response.headers["Cache-Control"] = "no-store"
        result = await extract_request(request, filename)
        if source_hash != result["source_sha256"]:
            raise HTTPException(409, "File differs from the previewed document")
        saved, created = await run_in_threadpool(save_pdf_extraction, db, result, user, audit)
        return {"created": created, "result": saved}

    @app.get("/v1/research/supplier-documents/pdf-history")
    def pdf_history(response: Response, user=Depends(permit("admin","manager","technical")),
                    db=Depends(get_db)):
        response.headers["Cache-Control"] = "no-store"
        return list_pdf_extractions(db)

    @app.get("/v1/research/supplier-documents/pdf-history/{source_hash}")
    def pdf_detail(source_hash: str, response: Response,
                   user=Depends(permit("admin","manager","technical")), db=Depends(get_db)):
        response.headers["Cache-Control"] = "no-store"
        found = get_pdf_extraction(db, source_hash)
        if found is None:
            raise HTTPException(404, "Extraction not found")
        return found


    @app.post("/v1/research/supplier-documents/catalog-link-check")
    def catalog_link_check(data: CatalogLinkRequest, response: Response,
                           user=Depends(permit("admin","manager","technical")),
                           db=Depends(get_db)):
        from .catalog_store import get_review
        from .catalog_link_validation import assess_catalog_link
        response.headers["Cache-Control"] = "no-store"
        snapshot = get_pdf_extraction(db, data.source_sha256)
        catalog = get_review(db, data.catalog_sha256)
        if snapshot is None or catalog is None:
            raise HTTPException(404, "Saved PDF or catalog not found")
        try:
            return assess_catalog_link(snapshot, catalog, data.product_code, data.as_of_date)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from None


    @app.get("/v1/research/supplier-documents/research-readiness")
    def research_readiness(response: Response,
                           user=Depends(permit("admin","manager","technical")),
                           db=Depends(get_db)):
        from .research_readiness import summarize_readiness
        response.headers["Cache-Control"] = "no-store"
        return summarize_readiness(db)
