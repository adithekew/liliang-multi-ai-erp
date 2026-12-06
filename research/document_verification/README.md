# Supplier Document Verification — Prototype Package

This package is the first isolated research slice for PT Liliang. It is not yet a PDF/OCR/LLM runtime and it does not claim scientific validation.

## Implemented

- Controlled document/evidence vocabulary from the supplier catalog guide.
- Exact field names for the 56-column `01_SUPPLIER_CATALOG` and 20-column `02_TECHNICAL_EVIDENCE` sheets.
- Separate product-level and evidence-level status domains.
- Traceable extracted-field and document-extraction data structures.
- Builder for evidence rows that always start at `PENDING`.
- Guard that rejects AI payloads attempting to set official Technical decision/audit fields.
- Basic field extraction, false-acceptance, evidence-locator, human evidence-support, and latency metrics.

## Not implemented yet

- PDF text-layer extraction.
- OCR for scanned pages.
- Document-type classifier.
- TDS/COA/SDS/certificate field extractors.
- LLM provider adapter.
- Rule-based technical comparison engine.
- Private document storage and ERP UI integration.

These components will be added after an authorized document inventory and confirmation of the actual workbook version. The supplier guide's page-14 example is a training illustration, not a supplier source document.

## Data handling

- Do not place supplier files, OCR text, extracted private fields, or private storage URLs in GitHub.
- Keep original files in approved private storage and record SHA-256.
- External LLM use must remain disabled until PT Liliang authorizes the specific data flow.
- AI findings are candidates for Technical review; they are not official verification statuses.

## Run tests

From the repository root:

```bash
python -m unittest tests.test_document_verification -v
```

The package is designed for Python 3.12 and uses only the standard library in this initial slice.
