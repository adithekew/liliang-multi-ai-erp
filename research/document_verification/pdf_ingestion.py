"""Private, offline-first PDF text extraction with an optional OCR fallback.

No files are uploaded or written by this module. OCR is attempted only for
pages with an insufficient embedded text layer. Tesseract is optional and
must be installed locally in the approved execution environment.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import shutil


class PDFIngestionError(ValueError):
    """The input cannot safely be processed as a PDF."""


class PDFDependencyError(RuntimeError):
    """The optional PDF/OCR dependencies are unavailable."""


class OCRUnavailableError(RuntimeError):
    """OCR was requested but the local OCR engine is unavailable."""


@dataclass(frozen=True, slots=True)
class PDFPageText:
    page_number: int
    text: str
    extraction_method: str
    character_count: int
    warning: str | None = None


@dataclass(frozen=True, slots=True)
class PDFExtractionResult:
    source_file_name: str
    file_sha256: str
    page_count: int
    pages: tuple[PDFPageText, ...]
    warnings: tuple[str, ...]

    @property
    def combined_text(self) -> str:
        return "\n\n".join(
            f"[Page {page.page_number}]\n{page.text}"
            for page in self.pages
            if page.text.strip()
        )

    @property
    def ocr_page_count(self) -> int:
        return sum(page.extraction_method.startswith("OCR") for page in self.pages)

    @property
    def text_layer_page_count(self) -> int:
        return sum(page.extraction_method == "PDF_TEXT" for page in self.pages)

    @property
    def pages_needing_review(self) -> tuple[int, ...]:
        return tuple(
            page.page_number
            for page in self.pages
            if page.warning or not page.text.strip()
        )


class TesseractOCREngine:
    """OCR a PyMuPDF page using a local Tesseract installation."""

    method_name = "OCR_TESSERACT"

    def __init__(self, *, language: str = "eng", dpi: int = 200) -> None:
        if dpi < 100 or dpi > 400:
            raise ValueError("OCR dpi must be between 100 and 400")
        self.language = language
        self.dpi = dpi

    def __call__(self, page) -> str:
        if not shutil.which("tesseract"):
            raise OCRUnavailableError(
                "Tesseract binary is not installed in this environment"
            )
        try:
            import pytesseract
            from PIL import Image
        except ImportError as exc:
            raise OCRUnavailableError(
                "Install the optional document-verification dependencies"
            ) from exc

        pixmap = page.get_pixmap(dpi=self.dpi, alpha=False)
        image = Image.open(BytesIO(pixmap.tobytes("png")))
        try:
            return pytesseract.image_to_string(
                image,
                lang=self.language,
                config="--psm 6",
            )
        except Exception as exc:
            raise OCRUnavailableError(f"Local Tesseract OCR failed: {exc}") from exc


def extract_pdf_bytes(
    pdf_bytes: bytes,
    *,
    source_file_name: str,
    ocr_engine=None,
    min_text_characters: int = 30,
    max_file_bytes: int = 30 * 1024 * 1024,
    max_pages: int = 100,
) -> PDFExtractionResult:
    """Extract embedded text page-by-page and OCR sparse pages when possible.

    The original bytes are hashed exactly as received. Text is never sent to an
    external API, and the function never persists the document or its contents.
    If OCR is unavailable, the page is returned with an explicit warning.
    """
    if not isinstance(pdf_bytes, bytes) or not pdf_bytes:
        raise PDFIngestionError("PDF content is empty")
    if len(pdf_bytes) > max_file_bytes:
        raise PDFIngestionError("PDF exceeds the configured maximum file size")
    if not pdf_bytes.startswith(b"%PDF-"):
        raise PDFIngestionError("File signature is not a PDF")
    if min_text_characters < 1:
        raise ValueError("min_text_characters must be positive")
    if max_pages < 1:
        raise ValueError("max_pages must be positive")

    try:
        import pymupdf
    except ImportError as exc:
        raise PDFDependencyError(
            "Install requirements-document-verification.txt to parse PDFs"
        ) from exc

    try:
        document = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    except Exception as exc:
        raise PDFIngestionError(f"PDF could not be opened: {exc}") from exc

    pages: list[PDFPageText] = []
    warnings: list[str] = []
    try:
        if document.needs_pass:
            raise PDFIngestionError(
                "Password-protected PDF is not processed; use an authorized "
                "decryption workflow before ingestion"
            )
        page_count = len(document)
        if page_count == 0:
            raise PDFIngestionError("PDF contains no pages")
        if page_count > max_pages:
            raise PDFIngestionError("PDF exceeds the configured maximum page count")

        local_ocr = ocr_engine if ocr_engine is not None else TesseractOCREngine()
        for index, page in enumerate(document):
            page_number = index + 1
            embedded_text = page.get_text("text") or ""
            if len(embedded_text.strip()) >= min_text_characters:
                pages.append(
                    PDFPageText(
                        page_number=page_number,
                        text=embedded_text,
                        extraction_method="PDF_TEXT",
                        character_count=len(embedded_text),
                    )
                )
                continue

            try:
                ocr_text = local_ocr(page)
                if ocr_text and len(ocr_text.strip()) > len(embedded_text.strip()):
                    pages.append(
                        PDFPageText(
                            page_number=page_number,
                            text=ocr_text,
                            extraction_method=getattr(local_ocr, "method_name", "OCR_CUSTOM"),
                            character_count=len(ocr_text),
                        )
                    )
                else:
                    warning = "OCR produced no additional usable text"
                    warnings.append(f"Page {page_number}: {warning}")
                    pages.append(
                        PDFPageText(
                            page_number=page_number,
                            text=embedded_text,
                            extraction_method="PDF_TEXT_INSUFFICIENT",
                            character_count=len(embedded_text),
                            warning=warning,
                        )
                    )
            except OCRUnavailableError as exc:
                warning = str(exc)
                warnings.append(f"Page {page_number}: {warning}")
                pages.append(
                    PDFPageText(
                        page_number=page_number,
                        text=embedded_text,
                        extraction_method="OCR_UNAVAILABLE",
                        character_count=len(embedded_text),
                        warning=warning,
                    )
                )
            except Exception as exc:
                warning = f"OCR failed: {type(exc).__name__}"
                warnings.append(f"Page {page_number}: {warning}")
                pages.append(
                    PDFPageText(
                        page_number=page_number,
                        text=embedded_text,
                        extraction_method="OCR_FAILED",
                        character_count=len(embedded_text),
                        warning=warning,
                    )
                )
    finally:
        document.close()

    return PDFExtractionResult(
        source_file_name=Path(source_file_name).name,
        file_sha256=sha256(pdf_bytes).hexdigest(),
        page_count=len(pages),
        pages=tuple(pages),
        warnings=tuple(warnings),
    )


def extract_pdf_file(path: str | Path, **kwargs) -> PDFExtractionResult:
    """Read a local file and pass its bytes to the non-persisting extractor."""
    source = Path(path)
    return extract_pdf_bytes(
        source.read_bytes(),
        source_file_name=source.name,
        **kwargs,
    )
