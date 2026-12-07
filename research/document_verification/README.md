# Supplier Document Verification — Research Prototype

This is an isolated Python research package for PT Liliang. It is not yet an ERP production module and it does not claim scientific validation.

## Implemented

- Workbook-aligned field vocabulary: 56 `01_SUPPLIER_CATALOG` fields and 20 `02_TECHNICAL_EVIDENCE` fields.
- Separate product-level and evidence-level status domains.
- PDF ingestion with original-file SHA-256, page-level embedded-text extraction, optional local Tesseract OCR fallback, file/page limits, and explicit warnings when OCR is unavailable.
- Conservative document-type classification with an abstain path, including Indonesian SDS headings.
- Bilingual English/Indonesian labelled-line extraction for the catalog fields covered by the current alias dictionary; explicit “data tidak tersedia” values are flagged as missing evidence rather than accepted as product values.
- **C1:** deterministic labelled-line extraction. It preserves exact source lines, page locators, units, result/specification context, and candidate metadata without assigning master-data IDs.
- **C2:** structured LLM extraction interface with exact quote/page validation. The optional Groq adapter is blocked by default and requires explicit company approval flags, a key, and an explicitly configured model.
- **C3:** deterministic checks for source traceability, exact supplier-SKU scope, expiry, COA lot/analysis date, certificate scope, and conflicting source values.
- Basic field extraction, false-acceptance, evidence-locator, human evidence-support, and latency metrics.
- Unit tests for the pipeline and its safety boundaries.

## Install optional dependencies

Run only in an approved private/offline research environment:

```bash
pip install -r requirements-document-verification.txt
```

PyMuPDF, Pillow, pytesseract and the Groq SDK are optional to the ERP application. Tesseract is an OS-level executable and must be installed separately with the required language packs. The base package can be imported and unit-tested without those optional dependencies.

## Run tests

From the repository root:

```bash
python -m unittest tests.test_document_verification -v
```

## C1 / C2 / C3 use

- C1 can be run end-to-end with `run_c1_pipeline(pdf_result, expected_supplier_sku=...)`.
- C2 can be run end-to-end with `run_c2_pipeline(pdf_result, expected_supplier_sku=..., provider=...)`; the default provider is disabled, and both field claims and metadata must cite exact source text on a specific page.
- C3 can be used directly with `validate_candidate_evidence(...)` and `detect_candidate_conflicts(...)`; supplier SKU, expiry, COA lot, and COA analysis date checks require their own source quotations.
- Create a metadata-only reproducibility record with `build_run_manifest(...)` and save it only to an approved private location with `write_run_manifest(...)`.
- Build the gold set with `compare_independent_labels(...)`, `finalize_agreed_labels(...)`, and `adjudicate_labels(...)`; split documents with `split_documents_by_group(...)` using pseudonymized supplier/template group IDs.

C3 requires a supplier SKU resolved from an approved supplier master record. It preserves case, punctuation, and leading zeros. A `SUPPORTED_CANDIDATE` finding means only that the configured evidence checks passed; it is not an official Technical decision.

## Privacy and data handling

- Do not place supplier files, OCR text, extracted private fields, API keys, or private storage URLs in GitHub.
- Keep original files in approved private storage and record SHA-256.
- No OCR or extraction code sends files or text to a network service.
- External LLM inference is disabled by default. The Groq adapter requires all of:
  - `LILIANG_EXTERNAL_LLM_DATA_APPROVED=true`
  - `LILIANG_ALLOW_EXTERNAL_LLM=true`
  - `GROQ_API_KEY`
  - `LILIANG_GROQ_MODEL`
- Do not enable these flags until PT Liliang explicitly approves the exact data flow and model/provider.
- AI findings are candidates for Technical review; they are not official verification statuses or certificates.

## Current limitations

- The parser is conservative and label-driven; it does not yet cover every supplier PDF layout or complex table structure. The private Neon import inventory contains 1,452 catalog rows from one source PDF, but that source file has not yet been recovered and independently processed by this package.
- OCR quality, multilingual OCR, table extraction, and certificate-scope extraction need evaluation on authorized real documents.
- The LLM provider has not been run on PT Liliang documents.
- No C1/C2/C3 experiment, accuracy score, or production deployment has been completed.


## Owner-reviewed catalog and staging API

Owner review is a separate catalog-level attestation. It does not prove a TDS/COA/SDS claim, a certificate's validity, or independent extraction accuracy. An owner statement is scoped to the exact source hash and parsed row count. Preserve original values and archive format observations rather than deleting them. Do not propagate this state to unrelated catalog imports.

The Python ERP pilot exposes two opt-in preview endpoints when `ENABLE_SUPPLIER_DOCUMENT_RESEARCH=true`:

- `POST /v1/research/supplier-documents/catalog-preview`: authenticated admin, technical or manager. JSON body: `source_text`.
- `POST /v1/research/supplier-documents/owner-review-preview`: authenticated admin or manager records the owner's explicit statement. JSON body: `source_text`, `source_sha256`, `row_count`, `owner_attestation`.

The hash is calculated from the UTF-8 representation of the submitted text, so preserve source line endings and any BOM when comparing hashes. Results are non-persistent previews, with no-store response headers; no production master data, Neon tables, technical evidence status or stock are updated. Enable only in a private staging service with an approved data-handling policy. No supplier data is included in this repository. The user-reported owner review of the provided 151-row excerpt is not yet independently adjudicated ground truth.
