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


## Persistent research staging (7 December 2026)

The previous preview endpoints remain non-persistent. The new persistence endpoints are:

- POST /v1/research/supplier-documents/owner-review (admin/manager): persist one owner-attested catalog per exact submitted text hash; insert review and ERP audit in one transaction. Duplicate requests return the original record without a new audit event.
- GET /v1/research/supplier-documents/reviews (admin/manager/technical): list up to 100 saved catalog attestations.
- GET /v1/research/supplier-documents/reviews/{source_hash} (admin/manager/technical): retrieve a saved review.
- GET /research/supplier-documents: web workspace; uses existing ERP session token and server-side API role checks.

The optional feature requires APP_ENV=research-staging, ENABLE_SUPPLIER_DOCUMENT_RESEARCH=true and a dedicated PostgreSQL DATABASE_URL. Do not use the existing ERP production/pilot database. The application installs research_catalog_reviews at boot. The owner attestation is immutable through the exposed API, not an independently certified or tamper-proof record. Format observations remain archived; no changes are made to master product, technical status or stock. User-reported owner review applies to the 151-row excerpt only.

### Render deployment (manual configuration)

Create a new free Python web service, region Singapore, using the existing repository and branch research/ai-supplier-document-verification. Build: pip install -r requirements.txt. Start: uvicorn app:app --host 0.0.0.0 --port $PORT. Health check: /healthz. Set APP_ENV=research-staging and ENABLE_SUPPLIER_DOCUMENT_RESEARCH=true. Set DATABASE_URL privately from the separate Neon project liliang-supplier-research-staging, database liliang_supplier_research. Set ADMIN_EMAIL, a unique strong ADMIN_PASSWORD and random SECRET_KEY (32+ characters) in Render's Environment dashboard, not in GitHub. Disable auto-deploy until staging acceptance. Test /readyz, ERP login, workspace URL, role access and saved review retrieval before importing company data.

CI run 47798423284 succeeded on code commit 3426e5826edf97c033e203a1439d8eca672215d5, including actual PostgreSQL authentication, catalog storage, idempotency, transaction audit and workspace JavaScript syntax. Fixtures are software tests, not scientific experimental data. Neon project provisioned separately; hosted Render service not yet created and the actual 151 rows have not been persisted on Neon.


## Hosted staging provisioning (8 December 2026)

Render service: https://liliang-supplier-research-staging.onrender.com
Dedicated Neon database: liliang_supplier_research, in project liliang-supplier-research-staging.

Start command is now `uvicorn research_staging:app --host 0.0.0.0 --port $PORT`.
This entry point serves an isolated setup page when configuration is incomplete. It exposes no ERP APIs in setup mode; /readyz returns HTTP 503. /healthz is a liveness response with ready=false, not evidence of application readiness. The configured database URI must use PostgreSQL and the dedicated research database name. The name check does not authenticate the database's project, so verify the Neon project manually. Demo product seeding is disabled for research-staging.

Nonsecret environment variables are configured on Render. The administrator must enter DATABASE_URL, ADMIN_EMAIL, ADMIN_PASSWORD and SECRET_KEY in the Render Environment dashboard. Use a unique password and a newly generated secret; never use example credentials. After saving, redeploy the current research branch. Verify /readyz and authenticated workspace before uploading the original 151-row catalog text and recording the owner statement. No data has been imported into hosted staging yet.


## Locked claim benchmark

Use `claim_benchmark.compare_methods(gold, methods)` only after independently reviewed claim labels are frozen. Each claim has a stable unique ID, source SHA-256, field, context, value and supported/unsupported gold decision. All arms must predict against the same claim IDs; absent predictions count as abstentions. A benchmark without unsupported gold claims yields an undefined (null) false acceptance rate, not zero. Report coverage, abstention rate and supported-claim recall alongside false acceptance to avoid rewarding universal abstention. The exact-value helper preserves case, units and leading zeros.

This module scores supplied decisions; it does not generate C1/C2/C3 predictions. C1/C2 extraction with shared validation is not yet a complete C2-vs-C3 ablation: freeze the same raw C2 outputs, predefine how baseline acceptance is derived, and apply C3 checks to those outputs without a second LLM call. Owner-reviewed catalog rows are not independent claim-level document verification labels. No real-data comparative results have been produced.


## Hosted PDF preview (8 December 2026)

The hosted staging database was checked after the administrator completed the owner-review workflow. One catalog record contains 151 rows, all OWNER_REVIEWED, with zero active format flags and one owner-review transaction audit. This is an operational integration result, not experimental accuracy or independently reviewed gold data.

The new role-gated POST /v1/research/supplier-documents/pdf-preview accepts application/pdf bytes and a filename query parameter. Limits: 5 MiB, 25 pages, 150,000 extracted characters, one concurrent analysis per process. It computes the original hash, extracts embedded page text and C1 candidates, and returns page-cited values and metadata. The catalog workspace displays the result. The preview neither saves files/results nor modifies the catalog or technical statuses. No LLM requests are made. Hosted OCR is explicitly disabled; sparse pages are marked for review. Local OCR tests remain independent. Full PDF storage, scanned-page OCR, C2 inference, C3 validation against approved mappings, independent annotation and experiments are not yet implemented in hosted UI. Use authorized PDFs only. The endpoint tests use generated fixtures for software testing, not scientific results.

## PDF extraction history

The new PDF-save endpoint reprocesses the original uploaded bytes and requires the preview SHA-256 to match. It stores server-generated C1 output (including quoted evidence, metadata, actor and timestamp) in research_pdf_extractions, with an atomic audit and one immutable snapshot per source hash. Original PDF bytes are not retained; keep authorized originals in the company's approved storage. Only admin, manager and technical roles may use this feature. A saved snapshot is not a Technical decision or an owner review. No external inference occurs. The browser supports explicit save and history retrieval. A later versioned-run mechanism is needed to compare extractor revisions on the same document; this store is for first-ingestion operational evidence, not comparative benchmark results. A retention and deletion policy is required before broad rollout of confidential document storage. The initial PDF-preview deployment (47f3080) is live; snapshot changes require their own successful CI and deployment. No new company PDFs were uploaded by this development session.


## Catalog-linked advisory validation (8 December 2026)

The PDF snapshot deployment at 9f2138623ed1ad224b2a96cff5f7a20325590f70 is live. The hosted database contains 151 catalog rows and the research_pdf_extractions table exists. No company PDF was submitted by this session.

POST /v1/research/supplier-documents/catalog-link-check accepts source_sha256, catalog_sha256, product_code and an explicit as_of_date. Only admin, manager and technical roles have access. The server loads the immutable saved extraction and owner-reviewed catalog, checks whether an explicitly cited supplier SKU matches the selected product code, and returns candidate C3 findings. It distinguishes missing, ambiguous, differing and matching codes. Numeric dates without an established locale are held for review; only ISO dates are accepted by this hosted preview. Catalog product codes are not an approved supplier-to-SKU mapping. Even an exact match is CODE_MATCH_ONLY; supported candidates are downgraded to human review until supplier identity and claim semantics are independently established. The preview does not persist findings, approve evidence, modify the 151 catalog records, or count as a C2-vs-C3 benchmark. The workspace can select a saved catalog product, a saved PDF and an as-of date. External LLM and hosted OCR remain disabled. Full C3 comparison requires the approved supplier master and Technical ground truth.

## Research readiness (9 December 2026)

The C3 UI correction at 9d443fc8c47750131d62c24bafc67fcdae42b3ea passed both CI workflows and is live in research staging. A read-only Neon check found one catalog snapshot (151 rows) and zero PDF extraction snapshots. The new authenticated GET /v1/research/supplier-documents/research-readiness reports catalog rows across snapshots and PDF counts by document type. Rows across catalog snapshots are not necessarily unique products. Gold claims and comparative metrics are null until a genuine benchmark is integrated; the readiness panel does not manufacture zero accuracy or use owner-reviewed products as document claim labels. UI regression tests verify unique HTML IDs and a single C3 click handler. Readiness changes require their own CI and deployment. External LLM and hosted OCR remain disabled; actual authorized TDS/COA/SDS files and independent labels are required for the experimental phase. No production data or settings were modified.

## Paired experiment runner (11 December 2026)

`paired_experiment.paired_extraction` executes C1 rule extraction and C2 structured LLM extraction on the same complete preprocessed PDF, then applies C3 deterministic checks to the exact C2 field sequence. C2 includes the existing schema and source quote checks for safe parsing; the C2-to-C3 ablation measures incremental technical checks, not the standalone contribution of quote validation. C3 does not call the LLM again or rewrite values. Record full code commit, dataset version, split, document hash, preprocessed-text hash, model identifier, assessment date, approved mapping reference, C2 fingerprint and stage timings. Timings exclude shared PDF/OCR preprocessing and must be reported as such. Supplier mapping references must be independently authorized; caller strings are not approval. Incomplete preprocessing or invalid model outputs raise errors; the operator must record failures in the locked corpus denominator rather than silently excluding them. Ambiguous dates and conflicting metadata route to review; scope and numerical specification adjudication still require domain evidence. The result contains confidential extracted values and must never be committed to GitHub. No default external provider is chosen; Groq remains blocked without explicit data-flow approval. This is a private callable experiment component, not a hosted inference endpoint or evidence of scientific results. Use separate blinded gold labels and a prespecified claim alignment protocol before calculating comparative metrics. Software fixture tests are not research data.
