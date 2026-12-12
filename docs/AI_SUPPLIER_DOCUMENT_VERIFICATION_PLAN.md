# AI Supplier Document Verification — Research Plan

**Project:** PT Liliang ERP Multi-AI  
**Target journal:** Jurnal Ilmu Komputer dan Teknologi (IKOMTI), SINTA 3  
**Status:** Research design and repository scaffold; no company-document experiment has been run.

## 1. Working title

**Evaluasi OCR dan LLM untuk Ekstraksi dan Validasi Bukti Teknis Supplier pada ERP**

The title is a working title. It is deliberately concise for the IKOMTI title-length rule; final wording will be checked against the final manuscript template.

## 2. Research objective

Evaluate whether a pipeline combining document text extraction/OCR, Large Language Model (LLM) structured extraction, and deterministic validation rules improves the extraction and verification of supplier-document evidence compared with a rule-based baseline.

The system is an assistant for evidence preparation and discrepancy detection. It does not authenticate a supplier, certify a product, or replace the Technical team's approval.

## 3. Source-of-truth workflow

The implementation must follow `Panduan_Katalog_Supplier_PT_Liliang.pdf` (23 November 2026):

- `01_SUPPLIER_CATALOG`: one row per supplier SKU; 56 product/catalog fields.
- `02_TECHNICAL_EVIDENCE`: one row per evidence claim; 20 evidence fields.
- `03_KAMUS_FIELD`: field definitions and data-entry rules.

The AI output must map to the workbook's exact field names. It must preserve the source wording and never infer an internal SKU, manufacturer, product grade, regulatory status, halal status, or other unsupported claim.

### 3.1 Primary document types

- `TDS`: technical specification, units, ranges, typical values, methods, and test conditions.
- `COA`: product and lot identity, analysis date, measured results, and specification limits. Measured result and limit must remain separate.
- `SDS`: product identity, revision, and section-specific safety information.

### 3.2 Supporting evidence types

The workbook's evidence-type vocabulary also includes `HALAL_CERT`, `ALLERGEN`, `GMO`, `REGULATORY`, and `OTHER`. These are supporting evidence types, not automatically equivalent to TDS/COA/SDS. Include them in the primary evaluation only when enough authorized examples are available.

For certificates, capture issuer, holder, document number/version, covered product/SKU, covered site or location when stated, issue date, expiry date, and exact scope evidence. Do not infer authenticity from appearance alone.

## 4. Status semantics — do not merge the two status domains

### Product-level `technical_verification_status`

`NOT_REVIEWED` → `IN_REVIEW` → one of:
- `VERIFIED`
- `CONDITIONAL`
- `INSUFFICIENT_EVIDENCE`
- `REJECTED`

### Evidence-level `review_status`

- `PENDING`
- `VERIFIED`
- `EXPIRED`
- `CONFLICT`
- `REJECTED`

The AI may produce candidate findings and flags, but it must not write the official product status, evidence review status, reviewer identity, or review date. Only an authorized Technical reviewer may record those decisions.

## 5. Evidence record requirements

Each extracted claim should be represented with:

- exact source filename and SHA-256 of the original bytes;
- evidence type, supplier ID, supplier SKU, and internal SKU only if an approved mapping exists;
- document title, number, version, issue date, and expiry date when present;
- page/section/table/row locator;
- exact verbatim value, preserving unit, comparator, range, method, and context;
- workbook field supported;
- extraction method, software/model version, and run identifier;
- review status initially `PENDING`.

A separate evidence row is required when one document supports multiple claims or when claims are supported by different page/section locations. The original file remains in private storage; the public repository may contain code and synthetic fixtures only.

## 6. Proposed pipeline

1. Receive a document through an authorized, private workflow.
2. Calculate SHA-256 and record file metadata.
3. Detect whether the PDF has a usable text layer.
4. Extract embedded PDF text; use OCR for scanned pages.
5. Classify the document type, with an abstain/unknown path.
6. Extract structured fields using a fixed schema and require page/section plus verbatim evidence for every extracted claim.
7. Normalize values only into separate normalized fields; preserve original text and units.
8. Run deterministic checks for identity, SKU mapping, lot, dates, expiry, scope, units, range semantics, and cross-document conflicts.
9. Produce candidate findings and unresolved questions.
10. Require Technical review before official workbook/ERP status changes.

External LLM processing is disabled by default. Company documents must not be sent to an external provider until PT Liliang has explicitly authorized that data flow. The first implementation should support a local/offline extraction path and a provider interface that can be enabled only under approved conditions.

## 7. Comparative experiments

All arms use the same authorized document corpus and the same preprocessed document text.

- **C1 — Rule baseline:** PDF text/OCR + deterministic pattern/rule extraction.
- **C2 — LLM extraction:** same PDF text/OCR + LLM structured extraction with a fixed schema.
- **C3 — Proposed method:** C2 + deterministic rule validation + evidence locator/quote checks + abstention for insufficient evidence.

Keep OCR engine/version, preprocessing, document set, prompt, LLM model/version, decoding settings, and runtime environment fixed or explicitly recorded. C3's rules must not silently modify the extracted verbatim value.

## 8. Ground truth and data split

Ground truth is created by two independent Technical reviewers, with adjudication for disagreements. Each labelled field must point to the source page/section and verbatim value. COA labels must separately identify lot, analysis date, measured result, and specification limit.

Split by supplier/template/document family where possible, not by random pages from the same source document. Freeze the test set before prompt or rule tuning. Do not use test examples for development.

A read-only metadata audit of the private Neon project found one supplier-catalog import batch classified `PENDING_TECHNICAL_VERIFICATION`, containing 1,452 product-detail rows from one source PDF across 65 source pages. The rows have source hashes and non-empty SKU values, but these are catalog-import counts, not verified product claims, document-level labels, or ground truth. The original PDF bytes are not present in the Neon object-storage buckets visible on the audited branch, and the default Neon branch is currently archived. The accessible supplier catalog guide's page-14 example remains a training illustration, not a supplier source document. The imported catalog is therefore a potential source for a later parser run only after the source PDF is recovered through an authorized channel and the branch/access status is resolved. Dataset size for TDS/COA/SDS and certificate evaluation remains **TBD after source-file inventory and Technical adjudication**; any earlier 60–90 document estimate is only a planning target, not an existing dataset or a statistical guarantee.

## 9. Evaluation metrics

### Extraction
- Field-level exact match.
- Micro and macro Precision, Recall, and F1.
- Document-level exact match for required fields.
- Separate results by document type and field family.

### Validation
- Precision, Recall, F1, and confusion matrix for candidate findings.
- False Acceptance Rate: unsupported/conflicting/expired/scope-mismatched claims incorrectly predicted as supported.
- Evidence locator/quote completeness.
- Human-reviewed evidence support rate.

### Efficiency
- Median and P95 processing time per document/page.
- Failure rate and manual-review rate.

LLM-reported confidence is not treated as a calibrated probability or a substitute for ground truth.

## 10. Research questions and hypotheses

- **RQ1:** How accurately do the three approaches extract supplier-document fields?
- **RQ2:** Does LLM extraction improve field-level extraction performance over the deterministic baseline?
- **RQ3:** Does adding deterministic validation reduce false acceptance of unsupported, conflicting, expired, or out-of-scope evidence?
- **RQ4:** What are the processing-time and manual-review trade-offs?

- **H1:** C2 improves field-level F1 over C1 on the locked test set.
- **H2:** C3 reduces False Acceptance Rate compared with C2, without unacceptable loss of supported-claim recall.

These are hypotheses to test, not results or guaranteed outcomes.

## 11. Data governance and safety

- Obtain company authorization and document-owner permission before processing.
- Keep original supplier documents and extracted sensitive content in approved private storage.
- Never commit supplier documents, personal data, API keys, database credentials, or private storage URLs to GitHub.
- Record source, authorization, SHA-256, ingestion time, software/model version, and reviewer.
- Quarantine unreadable, duplicate, unapproved, ambiguous, or incorrectly mapped documents.
- Preserve source text and unit semantics; do not convert units without an approved conversion rule and review.
- Never infer certification, regulatory compliance, food/pharma grade, or product suitability from missing evidence.
- Keep all official decisions human-approved and auditable.

## 12. Current implementation boundary

The current `main` branch contains the Python research pilot and a newer Rust ERP rebuild. The Rust rebuild README states that the Python pilot remains live until feature parity; the Rust milestone-1 workflow currently includes login, inquiry/matching, catalog, AI Lab, reports, admin users, and audit events. Document upload/verification is not yet an implemented module.

This research branch is isolated from `main`. Initial work is an offline research package and testable schema/validation logic. ERP UI integration should follow after the actual document corpus, field mapping, and privacy path are approved.

## 13. Release gates

Do not claim scientific validation or production readiness until all of the following are met:

1. Authorized real-document corpus inventoried and frozen.
2. Workbook field mapping checked against the actual workbook version.
3. Ground truth independently reviewed and adjudicated.
4. C1/C2/C3 run on the same locked test set.
5. Metrics and error analysis reproducible from saved manifests.
6. Private storage, access control, retention, and external-LLM policy approved.
7. Technical review and audit trail verified.


## 14. Implementation status — 6 December 2026

The isolated research branch now contains a runnable research software slice:

- PDF text-layer extraction, SHA-256 capture, page/file limits, and local Tesseract OCR fallback with explicit warnings. A dedicated CI run installed Tesseract and passed a scanned-PDF OCR fixture test.
- Conservative document-type classification with an abstain path, including Indonesian SDS headings.
- C1 deterministic English/Indonesian labelled-line extraction with page locators, verbatim source lines, page-level metadata quotations, and explicit missing-evidence flags.
- C2 structured LLM adapter with exact-quote validation for both catalog fields and document metadata. Groq is blocked by default and requires explicit company data-flow approval flags.
- C3 deterministic checks for exact supplier-SKU scope, page-cited expiry, COA lot/analysis date, certificate scope, and same-field conflicts.
- Integrated C1+C3 and C2+C3 pipeline runners using the same validation rules.
- Metadata-only experiment manifests that retain source hashes and run configuration without embedding supplier text or extracted values.
- Two-reviewer gold-label workflow, explicit adjudication, and deterministic group-level train/development/locked-test splitting.

The isolated document-verification CI passed 41 tests, including actual PDF text extraction, Tesseract OCR on generated fixtures, bilingual Indonesian SDS parsing, and missing-evidence handling. The base ERP CI also passed its integration and unit-test suite after the C1/C2/C3 orchestration fix. Subsequent gold-label tests are running on the latest branch head.

A separate 14-page SDS sample previously supplied was used only for a local parser smoke test: all 14 pages yielded embedded PDF text and the Indonesian heading classifier identified it as SDS. This file has not been committed to the repository or added to the PT Liliang research corpus because its relationship to the authorized supplier catalog has not been established.\n\nThese are implementation and synthetic-fixture test results, not company-document experiment results. Optional OCR/LLM dependencies are isolated in `requirements-document-verification.txt`; the ERP's main dependency set, Neon schema, and production deployment are unchanged.

No real supplier PDF has yet been processed by C1/C2/C3. The 1,452 imported catalog rows remain pending Technical verification, and the original PDF must be recovered from an authorized source before it can enter the locked research corpus. No accuracy, time-saving, or production-readiness claim is made.


## Research corpus revision — 11 December 2026

The user reports that internal TDS/COA/SDS documents are not available. The research is now proposed as an ERP implementation case at PT Liliang with a separate public external real-world document benchmark for extraction and advisory validation. The 151 owner-reviewed catalog records remain operational case data, not labels for public documents. No external issuer is claimed to be a PT Liliang supplier, and no public certificate will be mapped to a company SKU based merely on similar product names.

The registry public_pilot_registry.json records nine source-screened candidates (two TDS and one product specification, three batch/lot-specific COAs, and three SDS). These are discovery/pilot candidates only, not a locked corpus. Original bytes have not been successfully acquired in the assistant runtime, so hashes and page counts are unconfirmed for the acquired versions. Review permissions and actual downloaded versions, particularly the mutable Redox link; exclude confidential, generic COAs from batch-specific analysis, and duplicates. A historical document may be analyzed for extraction, not asserted to be currently valid. The public specification group is distinct from actual TDS where classification is evaluated.

Expand supplier/template diversity before locking an independent test corpus; exclude these inspected pilot documents from the final held-out benchmark if they inform tuning. Independent human annotations and adjudication remain necessary. Evaluate source-grounded extraction on external documents; evaluate C3 claim verification only where an independent external reference mapping and valid assessment conditions exist. Otherwise report abstention or exclude that specific claim from the predefined eligible validation population with reasons, not from extraction evaluation. Do not present external documents as company records or claim supplier certification, production readiness, or a measured benefit for PT Liliang. No synthetic research data. No external LLM authorization is implied by public availability; check source terms/provider data handling before inference. Revisit RQ3 and scope if genuine negative claims and appropriate independent reference evidence cannot be obtained. No experiment results have been generated by the registry update.


## Adjudication preparation v0.9 — 12 December 2026

All nine original public PDF files in the source ZIP were re-hashed against the Sumber sheet (9/9 match); all 44 pages were text-extracted for human inspection. The V0.9 workbook preserves the original Reviewer A and Reviewer B submissions, completes the previously truncated Reviewer B P066 locator using SDS-03 Section 7 > Storage, page 3, and adds full page text, a 66-slot source-check index, a human review checklist, and five AI-assisted source recommendations.

The five priority recommendations are not final decisions: P009 prefers the English-section label MALTODEXTRINS while documenting the Italian MALTODESTRINE variant; P016 retains the complete TDS-02 paragraph pending a field-scope decision because it overlaps shelf-life P015; P020 recommends Fluid as the Appearance row while Colour is a separate row; P060 recommends the explicitly labelled Product Name casing Maltodextrin; P066's value agrees and its locator is now complete. All 66 adjudication rows remain NOT_REVIEWED and the Gold Standard remains NOT_RELEASED.

Agreement diagnostics across the two submitted AI-assisted annotation sets: Presence 66/66 (Cohen's kappa 1.000), raw value exact 62/66, raw value case-insensitive 63/66, unit 66/66, page 66/66, and exact locator wording 14/66. These are agreement between AI-assisted submissions only, not independent human inter-rater reliability; locator wording is not equivalent to source-location disagreement. No C2/C3 inference or comparative scientific metrics are claimed. Human verification of all 66 slots and explicit release is required before running comparative experiments against Gold Standard.
