import unittest
import importlib.util
import shutil

from research.document_verification.evaluation import (
    evaluate_field_extraction,
    evidence_locator_completeness,
    false_acceptance_rate,
    human_evidence_support_rate,
    summarize_latency_ms,
)
from research.document_verification.schema import (
    CandidateFinding,
    DocumentExtraction,
    DocumentMetadataClaim,
    EvidenceReviewStatus,
    EvidenceType,
    ExtractedField,
    SUPPLIER_CATALOG_FIELDS,
    TECHNICAL_EVIDENCE_FIELDS,
    TechnicalVerificationStatus,
    build_pending_evidence_record,
    reject_ai_decision_fields,
)


class DocumentVerificationSchemaTests(unittest.TestCase):
    def test_workbook_field_counts_match_supplier_guide(self):
        self.assertEqual(len(SUPPLIER_CATALOG_FIELDS), 56)
        self.assertEqual(len(TECHNICAL_EVIDENCE_FIELDS), 20)
        self.assertEqual(len(set(SUPPLIER_CATALOG_FIELDS)), 56)
        self.assertEqual(len(set(TECHNICAL_EVIDENCE_FIELDS)), 20)

    def test_document_and_status_vocabularies_are_separate(self):
        self.assertEqual(EvidenceType.TDS.value, "TDS")
        self.assertEqual(EvidenceType.COA.value, "COA")
        self.assertEqual(EvidenceType.SDS.value, "SDS")
        self.assertIn("PENDING", {status.value for status in EvidenceReviewStatus})
        self.assertNotIn("IN_REVIEW", {status.value for status in EvidenceReviewStatus})
        self.assertIn("IN_REVIEW", {status.value for status in TechnicalVerificationStatus})
        self.assertNotIn("PENDING", {status.value for status in TechnicalVerificationStatus})

    def test_pending_evidence_record_preserves_source_and_does_not_approve(self):
        extracted = DocumentExtraction(
            source_file_name="supplier-tds.pdf",
            file_sha256="A" * 64,
            evidence_type=EvidenceType.TDS,
            supplier_id="SUP-001",
            supplier_sku="SKU-001",
            internal_sku=None,
            document_title="Technical Data Sheet",
            document_number="TDS-2026-01",
            document_version="Rev. 2",
            issue_date="2026-01-01",
            expiry_date=None,
            fields=(),
            extraction_method="PDF_TEXT",
            model_version=None,
            run_id="run-001",
        )
        field = ExtractedField(
            field_supported="physical_form",
            raw_value="Powder",
            verbatim_value="Physical form: Powder",
            page_or_section="Page 2, Physical properties",
            extraction_method="RULE",
        )
        record = build_pending_evidence_record(
            evidence_id="EV-001",
            extraction=extracted,
            field=field,
            private_storage_uri="private://supplier-docs/SUP-001/SKU-001/tds.pdf",
        )
        self.assertEqual(record.review_status, EvidenceReviewStatus.PENDING)
        self.assertEqual(record.file_sha256, "a" * 64)
        self.assertIsNone(record.internal_sku)
        self.assertEqual(record.verbatim_value, "Physical form: Powder")
        self.assertIsNone(record.reviewed_by_role)
        self.assertIsNone(record.review_date)

    def test_missing_source_locator_is_rejected(self):
        extracted = DocumentExtraction(
            source_file_name="supplier-tds.pdf",
            file_sha256="a" * 64,
            evidence_type=EvidenceType.TDS,
            supplier_id="SUP-001",
            supplier_sku="SKU-001",
            internal_sku=None,
            document_title=None,
            document_number=None,
            document_version=None,
            issue_date=None,
            expiry_date=None,
        )
        field = ExtractedField(
            field_supported="physical_form",
            raw_value="Powder",
            verbatim_value="",
            page_or_section=None,
        )
        with self.assertRaises(ValueError):
            build_pending_evidence_record(
                evidence_id="EV-002",
                extraction=extracted,
                field=field,
                private_storage_uri="private://docs/tds.pdf",
            )

    def test_ai_cannot_write_official_technical_or_master_fields(self):
        for payload in (
            {"halal_status": "CERTIFIED"},
            {"internal_sku": "INTERNAL-001"},
            {"review_status": "VERIFIED"},
            {"technical_verification_status": "VERIFIED"},
        ):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                reject_ai_decision_fields(payload)
        reject_ai_decision_fields(
            {"extracted_fields": [{"field_supported": "halal_status", "raw_value": "Certified"}]}
        )

    def test_unknown_internal_sku_is_not_invented(self):
        extracted = DocumentExtraction(
            source_file_name="supplier-tds.pdf",
            file_sha256="b" * 64,
            evidence_type=EvidenceType.TDS,
            supplier_id="SUP-001",
            supplier_sku="SKU-001",
            internal_sku=None,
            document_title=None,
            document_number=None,
            document_version=None,
            issue_date=None,
            expiry_date=None,
        )
        extracted.validate_integrity()
        self.assertIsNone(extracted.internal_sku)


class DocumentVerificationMetricTests(unittest.TestCase):
    def test_field_exact_match_is_case_and_whitespace_normalized(self):
        result = evaluate_field_extraction(
            [{"physical_form": "  POWDER ", "product_grade": "Food grade"}],
            [{"physical_form": "Powder", "product_grade": "food grade"}],
        )
        self.assertEqual(result["precision"], 1.0)
        self.assertEqual(result["recall"], 1.0)
        self.assertEqual(result["f1"], 1.0)
        self.assertEqual(result["document_exact_match_accuracy"], 1.0)
        self.assertEqual(result["macro_f1"], 1.0)
        self.assertIn("physical_form", result["per_field"])

    def test_wrong_value_counts_as_false_positive_and_false_negative(self):
        result = evaluate_field_extraction(
            [{"ph_value": "5.2", "density_value": "1.2 g/mL"}],
            [{"ph_value": "5.5"}],
        )
        self.assertEqual(result["true_positive"], 0)
        self.assertEqual(result["false_positive"], 2)
        self.assertEqual(result["false_negative"], 1)
        self.assertEqual(result["document_exact_match_accuracy"], 0.0)
        self.assertEqual(result["macro_f1"], 0.0)

    def test_false_acceptance_uses_only_unsupported_gold_claims(self):
        result = false_acceptance_rate(
            [
                CandidateFinding.SUPPORTED_CANDIDATE,
                CandidateFinding.NEEDS_HUMAN_REVIEW,
                CandidateFinding.CONFLICT_CANDIDATE,
                CandidateFinding.SUPPORTED_CANDIDATE,
            ],
            [
                CandidateFinding.CONFLICT_CANDIDATE,
                CandidateFinding.MISSING_EVIDENCE,
                CandidateFinding.EXPIRED_CANDIDATE,
                CandidateFinding.SUPPORTED_CANDIDATE,
            ],
        )
        self.assertEqual(result["false_acceptances"], 1)
        self.assertEqual(result["not_supported_references"], 3)
        self.assertAlmostEqual(result["false_acceptance_rate"], 1 / 3)

    def test_evidence_locator_completeness_requires_page_and_quote(self):
        result = evidence_locator_completeness(
            [
                ExtractedField("physical_form", "Powder", "Physical form: Powder", "Page 2"),
                ExtractedField("ph_value", "5.2", "pH: 5.2", None),
            ]
        )
        self.assertEqual(result["traceable_fields"], 1)
        self.assertEqual(result["locator_completeness"], 0.5)

    def test_human_evidence_support_rate_is_separate_from_llm_confidence(self):
        result = human_evidence_support_rate([True, False, True, True])
        self.assertEqual(result["human_reviewed_claims"], 4)
        self.assertEqual(result["evidence_support_rate"], 0.75)

    def test_latency_summary(self):
        result = summarize_latency_ms([100, 200, 300, 400, 500])
        self.assertEqual(result["n"], 5)
        self.assertEqual(result["median_ms"], 300)
        self.assertEqual(result["p95_ms"], 500)


class DocumentExtractionPipelineTests(unittest.TestCase):
    def test_pdf_ingestion_rejects_non_pdf_before_optional_import(self):
        from research.document_verification.pdf_ingestion import (
            PDFIngestionError,
            extract_pdf_bytes,
        )
        with self.assertRaises(PDFIngestionError):
            extract_pdf_bytes(
                b"not a pdf",
                source_file_name="not-a-pdf.txt",
            )

    @unittest.skipUnless(
        importlib.util.find_spec("pymupdf"),
        "optional PyMuPDF dependency is not installed in the base ERP CI",
    )
    def test_pdf_text_layer_extraction_and_sha256(self):
        import pymupdf
        from hashlib import sha256
        from research.document_verification.pdf_ingestion import extract_pdf_bytes
        document = pymupdf.open()
        page = document.new_page()
        page.insert_text(
            (72, 72),
            "TECHNICAL DATA SHEET\\nSupplier SKU: SKU-01\\nPhysical form: Powder",
        )
        pdf_bytes = document.tobytes()
        document.close()

        result = extract_pdf_bytes(
            pdf_bytes,
            source_file_name="../private/supplier-tds.pdf",
            min_text_characters=20,
        )
        self.assertEqual(result.source_file_name, "supplier-tds.pdf")
        self.assertEqual(result.file_sha256, sha256(pdf_bytes).hexdigest())
        self.assertEqual(result.text_layer_page_count, 1)
        self.assertIn("Physical form: Powder", result.combined_text)

    @unittest.skipUnless(
        __import__("importlib").util.find_spec("pymupdf"),
        "optional PyMuPDF dependency is not installed in the base ERP CI",
    )
    def test_pdf_ocr_fallback_accepts_a_local_custom_engine(self):
        import pymupdf
        from research.document_verification.pdf_ingestion import extract_pdf_bytes
        document = pymupdf.open()
        document.new_page()
        pdf_bytes = document.tobytes()
        document.close()

        class FakeLocalOCR:
            method_name = "OCR_TEST_DOUBLE"

            def __call__(self, page):
                return "Recovered text from a scanned supplier page"

        result = extract_pdf_bytes(
            pdf_bytes,
            source_file_name="scanned.pdf",
            ocr_engine=FakeLocalOCR(),
        )
        self.assertEqual(result.ocr_page_count, 1)
        self.assertEqual(result.pages[0].extraction_method, "OCR_TEST_DOUBLE")
        self.assertIn("Recovered text", result.pages[0].text)

    @unittest.skipUnless(
        importlib.util.find_spec("pymupdf") and shutil.which("tesseract"),
        "PyMuPDF and local Tesseract are required for the OCR integration test",
    )
    def test_tesseract_ocr_reads_a_scanned_pdf_page(self):
        from io import BytesIO
        from PIL import Image, ImageDraw, ImageFont
        import pymupdf
        from research.document_verification.pdf_ingestion import extract_pdf_bytes

        image = Image.new("RGB", (1800, 600), "white")
        draw = ImageDraw.Draw(image)
        font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        font = ImageFont.truetype(font_path, 78)
        draw.text((80, 90), "TECHNICAL DATA SHEET", fill="black", font=font)
        draw.text((80, 270), "Physical form: Powder", fill="black", font=font)
        image_buffer = BytesIO()
        image.save(image_buffer, format="PNG")

        document = pymupdf.open()
        page = document.new_page(width=900, height=300)
        page.insert_image(page.rect, stream=image_buffer.getvalue())
        pdf_bytes = document.tobytes()
        document.close()

        result = extract_pdf_bytes(
            pdf_bytes,
            source_file_name="scanned-tds.pdf",
            min_text_characters=20,
        )
        self.assertEqual(result.ocr_page_count, 1)
        self.assertEqual(result.pages[0].extraction_method, "OCR_TESSERACT")
        self.assertIn("Powder", result.pages[0].text)

    def test_classifier_identifies_clear_tds_and_abstains_on_unknown(self):
        from research.document_verification.document_classifier import classify_document_type
        tds = classify_document_type(
            "TECHNICAL DATA SHEET\nPhysical properties\nTypical properties"
        )
        unknown = classify_document_type("General supplier information without document cues")
        self.assertEqual(tds.evidence_type, EvidenceType.TDS)
        self.assertFalse(tds.abstained)
        self.assertIsNone(unknown.evidence_type)
        self.assertTrue(unknown.abstained)

    def test_rule_extractor_preserves_verbatim_lines_and_metadata(self):
        from research.document_verification.pdf_ingestion import PDFExtractionResult, PDFPageText
        from research.document_verification.rule_extractor import extract_rule_candidates
        pdf = PDFExtractionResult(
            source_file_name="sample-coa.pdf",
            file_sha256="c" * 64,
            page_count=1,
            pages=(
                PDFPageText(
                    page_number=1,
                    text=(
                        "CERTIFICATE OF ANALYSIS\n"
                        "Supplier SKU: SUP-009\n"
                        "Lot No: LOT-2026-04\n"
                        "Date of Analysis: 04/12/2026\n"
                        "pH Result: 5.4\n"
                        "pH Specification: 5.0 - 6.0"
                    ),
                    extraction_method="PDF_TEXT",
                    character_count=120,
                ),
            ),
            warnings=(),
        )
        result = extract_rule_candidates(pdf)
        self.assertEqual(result.classification.evidence_type, EvidenceType.COA)
        self.assertEqual(result.metadata["supplier_sku_candidate"], "SUP-009")
        self.assertEqual(result.metadata["lot_number"], "LOT-2026-04")
        self.assertTrue(any(item.metadata_field == "lot_number" and item.has_traceable_evidence for item in result.metadata_evidence))
        ph_fields = [item for item in result.fields if item.field_supported == "ph_value"]
        self.assertEqual(len(ph_fields), 2)
        self.assertEqual(ph_fields[0].raw_value, "5.4")
        self.assertEqual(ph_fields[0].context, "MEASURED_RESULT")
        self.assertEqual(ph_fields[1].context, "SPECIFICATION_LIMIT")
        self.assertIn("pH Result: 5.4", ph_fields[0].verbatim_value)

    def test_indonesian_sds_labels_capture_metadata_without_inventing_supplier_sku(self):
        from research.document_verification.pdf_ingestion import PDFExtractionResult, PDFPageText
        from research.document_verification.rule_extractor import extract_rule_candidates
        pdf = PDFExtractionResult(
            source_file_name="indonesian-sds-fixture.pdf",
            file_sha256="a" * 64,
            page_count=1,
            pages=(
                PDFPageText(
                    page_number=1,
                    text=(
                        "Sigma T6381\n"
                        "Halaman 1 dari 14\n"
                        "The life science business of Merck\n"
                        "LEMBAR DATA KESELAMATAN\n"
                        "Versi 8.2\n"
                        "Revisi tanggal 13.11.2025\n"
                        "Tanggal Cetak 19.11.2026\n"
                        "Nama produk\n"
                        ": Example reagent with\n"
                        "trimethylchlorosilane\n"
                        "Nomor Produk\n"
                        ": MFR-001\n"
                        "Merek\n"
                        ": Sigma\n"
                        "Perusahaan\n"
                        ": Supplier Example Ltd\n"
                        "Kondisi penyimpanan\n"
                        "Simpan wadah tertutup rapat\n"
                        "di tempat sejuk.\n"
                        "Bau\n"
                        "Data tidak tersedia\n"
                        "BAGIAN 2: Identifikasi bahaya"
                    ),
                    extraction_method="PDF_TEXT",
                    character_count=300,
                ),
            ),
            warnings=(),
        )
        result = extract_rule_candidates(pdf)
        self.assertEqual(result.classification.evidence_type, EvidenceType.SDS)
        self.assertEqual(result.metadata["document_title_candidate"], "LEMBAR DATA KESELAMATAN")
        self.assertEqual(result.metadata["document_version"], "8.2")
        self.assertEqual(result.metadata["revision_date"], "13.11.2025")
        self.assertEqual(result.metadata["print_date"], "19.11.2026")
        self.assertEqual(result.metadata["manufacturer_product_code_candidate"], "MFR-001")
        self.assertNotIn("supplier_sku_candidate", result.metadata)
        self.assertEqual(result.metadata["supplier_name_candidate"], "Supplier Example Ltd")
        product_name = next(item for item in result.fields if item.field_supported == "product_name_official")
        self.assertEqual(product_name.raw_value, "Example reagent with trimethylchlorosilane")
        storage = next(item for item in result.fields if item.field_supported == "storage_conditions")
        self.assertEqual(storage.raw_value, "Simpan wadah tertutup rapat di tempat sejuk.")
        odor = next(item for item in result.fields if item.field_supported == "odor")
        self.assertEqual(odor.context, "MISSING_EVIDENCE")

    def test_rule_extraction_does_not_assign_supplier_master_ids(self):
        from research.document_verification.pdf_ingestion import PDFExtractionResult, PDFPageText
        from research.document_verification.rule_extractor import extract_rule_candidates
        pdf = PDFExtractionResult(
            source_file_name="sample-tds.pdf",
            file_sha256="d" * 64,
            page_count=1,
            pages=(
                PDFPageText(
                    page_number=1,
                    text="TECHNICAL DATA SHEET\nPhysical form: Powder",
                    extraction_method="PDF_TEXT",
                    character_count=50,
                ),
            ),
            warnings=(),
        )
        result = extract_rule_candidates(pdf)
        with self.assertRaises(ValueError):
            result.to_document_extraction(supplier_id="", supplier_sku="SUP-009")
        mapped = result.to_document_extraction(
            supplier_id="MASTER-SUP-001",
            supplier_sku="SUP-009",
            internal_sku=None,
        )
        self.assertEqual(mapped.supplier_id, "MASTER-SUP-001")
        self.assertIsNone(mapped.internal_sku)

    def test_llm_payload_requires_exact_source_quote_and_known_field(self):
        from research.document_verification.llm_extractor import (
            LLMOutputValidationError,
            validate_llm_payload,
        )
        base = {
            "document_type": "TDS",
            "document_metadata": {"document_number": {"raw_value": "TDS-001", "verbatim_value": "Document number: TDS-001", "page_number": 1}},
            "fields": [
                {
                    "field_supported": "physical_form",
                    "raw_value": "Powder",
                    "verbatim_value": "Physical form: Powder",
                    "page_number": 1,
                    "unit": None,
                    "normalized_value": None,
                    "context": "DOCUMENT_STATEMENT",
                }
            ],
        }
        valid = validate_llm_payload(
            base,
            pages={1: "TECHNICAL DATA SHEET\nPhysical form: Powder\nDocument number: TDS-001"},
            source_file_name="sample-tds.pdf",
            file_sha256="e" * 64,
            model_version="test-model",
        )
        self.assertEqual(valid.evidence_type, EvidenceType.TDS)
        self.assertEqual(valid.fields[0].page_or_section, "Page 1")
        self.assertEqual(valid.metadata_evidence[0].page_or_section, "Page 1")
        invalid = {
            **base,
            "fields": [{**base["fields"][0], "verbatim_value": "Physical form: Liquid"}],
        }
        with self.assertRaises(LLMOutputValidationError):
            validate_llm_payload(
                invalid,
                pages={1: "TECHNICAL DATA SHEET\nPhysical form: Powder\nDocument number: TDS-001"},
                source_file_name="sample-tds.pdf",
                file_sha256="e" * 64,
                model_version="test-model",
            )

    def test_llm_payload_rejects_decision_fields_and_unapproved_field_names(self):
        from research.document_verification.llm_extractor import (
            LLMOutputValidationError,
            validate_llm_payload,
        )
        for payload in (
            {"technical_verification_status": "VERIFIED"},
            {"document_type": "TDS", "fields": [{"field_supported": "invented_field"}]},
        ):
            with self.subTest(payload=payload), self.assertRaises((ValueError, LLMOutputValidationError)):
                validate_llm_payload(
                    payload,
                    pages={1: "Physical form: Powder"},
                    source_file_name="sample-tds.pdf",
                    file_sha256="f" * 64,
                    model_version="test-model",
                )

    def test_llm_provider_is_disabled_by_default(self):
        from research.document_verification.llm_extractor import (
            DisabledLLMProvider,
            ProviderDisabledError,
        )
        with self.assertRaises(ProviderDisabledError):
            DisabledLLMProvider().complete_json(system_prompt="x", user_prompt="y")


class IntegratedPipelineTests(unittest.TestCase):
    def _pdf(self, text):
        from hashlib import sha256
        from research.document_verification.pdf_ingestion import PDFExtractionResult, PDFPageText
        raw = text.encode("utf-8")
        return PDFExtractionResult(
            source_file_name="pipeline-fixture.pdf",
            file_sha256=sha256(raw).hexdigest(),
            page_count=1,
            pages=(
                PDFPageText(
                    page_number=1,
                    text=text,
                    extraction_method="PDF_TEXT",
                    character_count=len(text),
                ),
            ),
            warnings=(),
        )

    def test_c1_pipeline_runs_rules_and_shared_c3_checks(self):
        from research.document_verification.pipeline import run_c1_pipeline
        pdf = self._pdf(
            "TECHNICAL DATA SHEET\n"
            "Supplier SKU: SKU-01\n"
            "Physical form: Powder\n"
            "Issue date: 2026-01-01"
        )
        extraction, result = run_c1_pipeline(
            pdf,
            expected_supplier_sku="SKU-01",
        )
        self.assertEqual(result.method, "C1_RULE_BASELINE_PLUS_C3")
        self.assertEqual(extraction.classification.evidence_type, EvidenceType.TDS)
        self.assertEqual(len(result.fields), 1)
        self.assertEqual(
            result.fields[0].validation.finding,
            CandidateFinding.SUPPORTED_CANDIDATE,
        )

    def test_c1_pipeline_holds_claim_when_supplier_sku_is_not_cited(self):
        from research.document_verification.pipeline import run_c1_pipeline
        pdf = self._pdf("TECHNICAL DATA SHEET\nPhysical form: Powder")
        _, result = run_c1_pipeline(pdf, expected_supplier_sku="SKU-01")
        self.assertEqual(
            result.fields[0].validation.finding,
            CandidateFinding.NEEDS_HUMAN_REVIEW,
        )

    def test_run_manifest_contains_provenance_but_no_source_content(self):
        from research.document_verification.manifest import (
            build_run_manifest,
            manifest_fingerprint,
        )
        from research.document_verification.pipeline import run_c1_pipeline
        pdf = self._pdf(
            "TECHNICAL DATA SHEET\\n"
            "Supplier SKU: SKU-01\\n"
            "Physical form: Powder"
        )
        _, result = run_c1_pipeline(pdf, expected_supplier_sku="SKU-01")
        manifest = build_run_manifest(
            pdf,
            result,
            run_id="RUN-TEST-001",
            dataset_version="fixture-v1",
            split="exploratory",
            code_commit="test-commit",
            prompt_version=None,
        )
        serialized = str(manifest)
        self.assertEqual(manifest["source_sha256"], pdf.file_sha256)
        self.assertNotIn("Physical form: Powder", serialized)
        self.assertNotIn("pipeline-fixture.pdf", serialized)
        self.assertEqual(len(manifest_fingerprint(manifest)), 64)

    def test_c2_pipeline_uses_same_c3_validation(self):
        from research.document_verification.pipeline import run_c2_pipeline

        class FakeProvider:
            model_version = "synthetic-test-model"

            def complete_json(self, *, system_prompt, user_prompt):
                return {
                    "document_type": "TDS",
                    "document_metadata": {
                        "supplier_sku_candidate": {
                            "raw_value": "SKU-01",
                            "verbatim_value": "Supplier SKU: SKU-01",
                            "page_number": 1,
                        }
                    },
                    "fields": [
                        {
                            "field_supported": "physical_form",
                            "raw_value": "Powder",
                            "verbatim_value": "Physical form: Powder",
                            "page_number": 1,
                            "unit": None,
                            "normalized_value": None,
                            "context": "DOCUMENT_STATEMENT",
                        }
                    ],
                }

        pdf = self._pdf(
            "TECHNICAL DATA SHEET\n"
            "Supplier SKU: SKU-01\n"
            "Physical form: Powder"
        )
        extraction, result = run_c2_pipeline(
            pdf,
            expected_supplier_sku="SKU-01",
            provider=FakeProvider(),
            run_id="synthetic-test-run",
        )
        self.assertEqual(result.method, "C2_LLM_PLUS_C3")
        self.assertEqual(extraction.model_version, "synthetic-test-model")
        self.assertEqual(
            result.fields[0].validation.finding,
            CandidateFinding.SUPPORTED_CANDIDATE,
        )


class GoldStandardAndSplitTests(unittest.TestCase):
    def _label(self, reviewer, value="Powder", quote="Physical form: Powder"):
        from research.document_verification.gold_standard import ReviewerFieldLabel
        return ReviewerFieldLabel(
            document_sha256="a" * 64,
            split_group_id="supplier-group-001",
            field_supported="physical_form",
            value=value,
            verbatim_value=quote,
            page_or_section="Page 2, Physical properties",
            reviewer_code=reviewer,
            review_round="round-1",
            context="DOCUMENT_STATEMENT",
        )

    def test_independent_reviewers_can_finalize_matching_labels(self):
        from research.document_verification.gold_standard import (
            AgreementStatus,
            compare_independent_labels,
            finalize_agreed_labels,
        )
        first = self._label("TECH-01")
        second = self._label("TECH-02")
        self.assertEqual(
            compare_independent_labels(first, second),
            AgreementStatus.AGREED,
        )
        gold = finalize_agreed_labels(first, second)
        self.assertEqual(gold.agreement_status, AgreementStatus.AGREED)
        self.assertEqual(len(gold.reviewer_codes), 2)

    def test_disagreement_requires_a_distinct_adjudicator(self):
        from research.document_verification.gold_standard import (
            AgreementStatus,
            adjudicate_labels,
            compare_independent_labels,
            finalize_agreed_labels,
        )
        first = self._label("TECH-01", "Powder", "Physical form: Powder")
        second = self._label("TECH-02", "Liquid", "Physical form: Liquid")
        self.assertEqual(
            compare_independent_labels(first, second),
            AgreementStatus.PENDING_ADJUDICATION,
        )
        with self.assertRaises(ValueError):
            finalize_agreed_labels(first, second)
        gold = adjudicate_labels(
            first,
            second,
            adjudicated_value="Powder",
            adjudicated_verbatim_value="Physical form: Powder",
            adjudicated_page_or_section="Page 2",
            adjudicator_code="TECH-LEAD",
        )
        self.assertEqual(gold.agreement_status, AgreementStatus.ADJUDICATED)
        self.assertEqual(gold.adjudicator_code, "TECH-LEAD")

    def test_same_person_cannot_supply_both_independent_labels(self):
        from research.document_verification.gold_standard import compare_independent_labels
        with self.assertRaises(ValueError):
            compare_independent_labels(self._label("TECH-01"), self._label("TECH-01"))

    def test_reviewers_must_label_same_group_and_review_round(self):
        from dataclasses import replace
        from research.document_verification.gold_standard import compare_independent_labels
        first = self._label("TECH-01")
        second = self._label("TECH-02")
        with self.assertRaises(ValueError):
            compare_independent_labels(first, replace(second, split_group_id="different-group"))
        with self.assertRaises(ValueError):
            compare_independent_labels(first, replace(second, review_round="round-2"))

    def test_group_split_is_deterministic_and_has_no_supplier_group_leakage(self):
        from research.document_verification.gold_standard import split_documents_by_group
        groups = {
            "doc-a": "supplier-01",
            "doc-b": "supplier-01",
            "doc-c": "supplier-02",
            "doc-d": "supplier-03",
            "doc-e": "supplier-04",
            "doc-f": "supplier-05",
            "doc-g": "supplier-06",
        }
        first = split_documents_by_group(groups, seed=19)
        second = split_documents_by_group(groups, seed=19)
        self.assertEqual(first, second)
        group_assignments = {}
        for document_id, group_id in groups.items():
            group_assignments.setdefault(group_id, set()).add(first[document_id])
        self.assertTrue(all(len(splits) == 1 for splits in group_assignments.values()))
        self.assertEqual(set(first.values()), {"train", "development", "locked_test"})

    def test_group_split_requires_three_independent_groups(self):
        from research.document_verification.gold_standard import split_documents_by_group
        with self.assertRaises(ValueError):
            split_documents_by_group(
                {"doc-a": "supplier-01", "doc-b": "supplier-01", "doc-c": "supplier-02"}
            )


class TechnicalValidationTests(unittest.TestCase):
    def setUp(self):
        self.field = ExtractedField(
            field_supported="physical_form",
            raw_value="Powder",
            verbatim_value="Physical form: Powder",
            page_or_section="Page 1",
        )

    def test_exact_supplier_sku_passes_but_case_mismatch_does_not(self):
        from research.document_verification.technical_validation import (
            TechnicalValidationContext,
            validate_candidate_evidence,
        )
        passed = validate_candidate_evidence(
            self.field,
            TechnicalValidationContext(
                evidence_type=EvidenceType.TDS,
                expected_supplier_sku="001-AbC",
                observed_supplier_sku="001-AbC",
                supplier_sku_evidence=DocumentMetadataClaim(
                    "supplier_sku_candidate", "001-AbC", "Supplier SKU: 001-AbC", "Page 1"
                ),
            ),
        )
        mismatch = validate_candidate_evidence(
            self.field,
            TechnicalValidationContext(
                evidence_type=EvidenceType.TDS,
                expected_supplier_sku="001-AbC",
                observed_supplier_sku="001-abc",
                supplier_sku_evidence=DocumentMetadataClaim(
                    "supplier_sku_candidate", "001-abc", "Supplier SKU: 001-abc", "Page 1"
                ),
            ),
        )
        self.assertEqual(passed.finding, CandidateFinding.SUPPORTED_CANDIDATE)
        self.assertEqual(mismatch.finding, CandidateFinding.SCOPE_MISMATCH_CANDIDATE)

    def test_explicitly_unavailable_source_value_is_missing_evidence(self):
        from research.document_verification.technical_validation import (
            TechnicalValidationContext,
            validate_candidate_evidence,
        )
        unavailable = ExtractedField(
            field_supported="odor",
            raw_value="Data tidak tersedia",
            verbatim_value="Bau\\nData tidak tersedia",
            page_or_section="Page 1",
            context="MISSING_EVIDENCE",
        )
        result = validate_candidate_evidence(
            unavailable,
            TechnicalValidationContext(
                evidence_type=EvidenceType.SDS,
                expected_supplier_sku="SKU-01",
                observed_supplier_sku=None,
            ),
        )
        self.assertEqual(result.finding, CandidateFinding.MISSING_EVIDENCE)

    def test_expired_certificate_is_flagged_not_approved(self):
        from datetime import date
        from research.document_verification.technical_validation import (
            TechnicalValidationContext,
            validate_candidate_evidence,
        )
        result = validate_candidate_evidence(
            self.field,
            TechnicalValidationContext(
                evidence_type=EvidenceType.HALAL_CERT,
                expected_supplier_sku="SKU-01",
                observed_supplier_sku="SKU-01",
                supplier_sku_evidence=DocumentMetadataClaim(
                    "supplier_sku_candidate", "SKU-01", "Supplier SKU: SKU-01", "Page 1"
                ),
                as_of_date=date(2026, 12, 6),
                expiry_date="2026-12-01",
                expiry_date_evidence=DocumentMetadataClaim(
                    "expiry_date", "2026-12-01", "Expiry date: 2026-12-01", "Page 1"
                ),
                certificate_scope_match=True,
            ),
        )
        self.assertEqual(result.finding, CandidateFinding.EXPIRED_CANDIDATE)

    def test_certificate_without_expiry_or_scope_is_held_for_review(self):
        from research.document_verification.technical_validation import (
            TechnicalValidationContext,
            validate_candidate_evidence,
        )
        result = validate_candidate_evidence(
            self.field,
            TechnicalValidationContext(
                evidence_type=EvidenceType.HALAL_CERT,
                expected_supplier_sku="SKU-01",
                observed_supplier_sku="SKU-01",
                supplier_sku_evidence=DocumentMetadataClaim(
                    "supplier_sku_candidate", "SKU-01", "Supplier SKU: SKU-01", "Page 1"
                ),
                certificate_scope_match=None,
            ),
        )
        self.assertEqual(result.finding, CandidateFinding.NEEDS_HUMAN_REVIEW)

    def test_coa_requires_lot_and_analysis_date(self):
        from research.document_verification.technical_validation import (
            TechnicalValidationContext,
            validate_candidate_evidence,
        )
        result = validate_candidate_evidence(
            self.field,
            TechnicalValidationContext(
                evidence_type=EvidenceType.COA,
                expected_supplier_sku="SKU-01",
                observed_supplier_sku="SKU-01",
                supplier_sku_evidence=DocumentMetadataClaim(
                    "supplier_sku_candidate", "SKU-01", "Supplier SKU: SKU-01", "Page 1"
                ),
                lot_number=None,
                analysis_date="2026-12-01",
            ),
        )
        self.assertEqual(result.finding, CandidateFinding.NEEDS_HUMAN_REVIEW)

    def test_validation_context_is_built_from_metadata_evidence(self):
        from research.document_verification.technical_validation import build_validation_context
        metadata = (
            DocumentMetadataClaim(
                "supplier_sku_candidate", "SKU-01", "Supplier SKU: SKU-01", "Page 1"
            ),
            DocumentMetadataClaim(
                "lot_number", "LOT-01", "Lot No: LOT-01", "Page 2"
            ),
            DocumentMetadataClaim(
                "analysis_date", "01/12/2026", "Date of Analysis: 01/12/2026", "Page 2"
            ),
        )
        context = build_validation_context(
            evidence_type=EvidenceType.COA,
            expected_supplier_sku="SKU-01",
            metadata_evidence=metadata,
        )
        self.assertEqual(context.observed_supplier_sku, "SKU-01")
        self.assertEqual(context.lot_number, "LOT-01")
        self.assertEqual(context.analysis_date, "01/12/2026")
        self.assertEqual(context.lot_number_evidence.page_or_section, "Page 2")

    def test_complete_coa_evidence_passes_only_after_metadata_quotes_are_linked(self):
        from research.document_verification.technical_validation import (
            TechnicalValidationContext,
            validate_candidate_evidence,
        )
        result = validate_candidate_evidence(
            self.field,
            TechnicalValidationContext(
                evidence_type=EvidenceType.COA,
                expected_supplier_sku="SKU-01",
                observed_supplier_sku="SKU-01",
                supplier_sku_evidence=DocumentMetadataClaim(
                    "supplier_sku_candidate", "SKU-01", "Supplier SKU: SKU-01", "Page 1"
                ),
                lot_number="LOT-01",
                lot_number_evidence=DocumentMetadataClaim(
                    "lot_number", "LOT-01", "Lot No: LOT-01", "Page 1"
                ),
                analysis_date="01/12/2026",
                analysis_date_evidence=DocumentMetadataClaim(
                    "analysis_date", "01/12/2026", "Date of Analysis: 01/12/2026", "Page 1"
                ),
            ),
        )
        self.assertEqual(result.finding, CandidateFinding.SUPPORTED_CANDIDATE)
        self.assertFalse(result.blocking)

    def test_conflicting_values_are_detected_with_same_context_and_unit(self):
        from research.document_verification.technical_validation import (
            CandidateClaim,
            detect_candidate_conflicts,
        )
        claims = (
            CandidateClaim(
                "SKU-01",
                ExtractedField("physical_form", "Powder", "Physical form: Powder", "Page 1", context="DOCUMENT_STATEMENT"),
                "DOC-1",
            ),
            CandidateClaim(
                "SKU-01",
                ExtractedField("physical_form", "Liquid", "Physical form: Liquid", "Page 2", context="DOCUMENT_STATEMENT"),
                "DOC-2",
            ),
        )
        findings = detect_candidate_conflicts(claims)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].finding, CandidateFinding.CONFLICT_CANDIDATE)



class CatalogExcerptTests(unittest.TestCase):
    def test_wrapped_rows_and_raw_dosage(self):
        from research.document_verification.catalog_parser import parse_catalog
        data = ("NO. KODE\nPRODUK\nNAMA\nPRODUK\nJENIS\nPRODUK\nPEMAKAIAN KOMPOSISI\n"
                "2 CODE#A SAMPLE POWDER\nFLAVOR\nPowder Bakery. 0.1% - 0.2%\n"
                "5 0007 SAMPLE FLAVOR Liquid Beverage 0.002\n"
                "8 EX-1 SAMPLE Oil Bakery 3% above\n")
        result = parse_catalog(data.encode())
        self.assertEqual(result["issues"], [])
        rows = result["rows"]
        self.assertEqual([r["row_number"] for r in rows], [2, 5, 8])
        self.assertEqual(rows[0]["product_name"], "SAMPLE POWDER FLAVOR")
        self.assertEqual((rows[0]["line_start"], rows[0]["line_end"]), (8, 10))
        self.assertEqual(rows[1]["product_code"], "0007")
        self.assertIn("DOSAGE_UNIT_UNSPECIFIED", rows[1]["flags"])
        self.assertIn("OPEN_ENDED_DOSAGE", rows[2]["flags"])
        self.assertTrue(all(r["review_status"] == "PENDING" for r in rows))

    def test_duplicates_and_malformed_rows_are_not_silently_discarded(self):
        from research.document_verification.catalog_parser import parse_catalog
        result = parse_catalog(b"1 A SAMPLE Liquid Bakery 1%\n2 A SAMPLE Oil Bakery 2%\n3 B UNKNOWN\n")
        self.assertEqual(len(result["rows"]), 2)
        self.assertEqual(len(result["issues"]), 1)
        self.assertTrue(all("DUPLICATE_PRODUCT_CODE" in r["flags"] for r in result["rows"]))



class OwnerReviewTests(unittest.TestCase):
    def test_owner_attestation_is_scoped_and_preserves_source(self):
        from research.document_verification.catalog_parser import parse_catalog
        from research.document_verification.owner_review import record_owner_review
        data = parse_catalog(b"1 X TEST Oil Bakery 0.002\n")
        reviewed = record_owner_review(data, expected_sha256=data["source_sha256"],
                                      actor_ref="test-manager", attestation="Owner reviewed this excerpt",
                                      expected_row_count=1)
        self.assertEqual(reviewed["rows"][0]["review_status"], "OWNER_REVIEWED")
        self.assertEqual(reviewed["rows"][0]["flags"], [])
        self.assertEqual(reviewed["rows"][0]["archived_format_notes"], ["DOSAGE_UNIT_UNSPECIFIED"])
        self.assertEqual(reviewed["rows"][0]["composition_column_raw"], "0.002")
        self.assertEqual(data["rows"][0]["review_status"], "PENDING")
        self.assertFalse(reviewed["owner_review"]["independent_technical_validation"])
        self.assertFalse(reviewed["owner_review"]["recorded_in_erp"])

    def test_reject_mismatched_hash_count_and_parse_errors(self):
        from research.document_verification.catalog_parser import parse_catalog
        from research.document_verification.owner_review import record_owner_review
        data = parse_catalog(b"1 X TEST Oil Bakery 1%\n")
        for sha, count in (("0"*64, 1), (data["source_sha256"], 2)):
            with self.assertRaises(ValueError):
                record_owner_review(data, expected_sha256=sha, expected_row_count=count,
                                    actor_ref="test", attestation="Owner reviewed this excerpt")
        bad = parse_catalog(b"1 X TEST Oil Bakery 1%\n2 Y UNKNOWN\n")
        with self.assertRaises(ValueError):
            record_owner_review(bad, expected_sha256=bad["source_sha256"], expected_row_count=1,
                                actor_ref="test", attestation="Owner reviewed this excerpt")

    @unittest.skipUnless(importlib.util.find_spec("fastapi") and importlib.util.find_spec("httpx"),
                         "requires ERP API dependencies")
    def test_api_role_gate_and_hash_binding(self):
        from fastapi import FastAPI, Header, HTTPException
        from fastapi.testclient import TestClient
        from research.document_verification.catalog_api import mount_catalog_review
        app = FastAPI()
        def permit(*roles):
            def check(x_role: str = Header(default="")):
                if not x_role:
                    raise HTTPException(401)
                if x_role not in roles:
                    raise HTTPException(403)
                return {"id": 1, "role": x_role}
            return check
        mount_catalog_review(app, permit)
        client = TestClient(app)
        root = "/v1/research/supplier-documents/"
        source = {"source_text": "1 X TEST Oil Bakery 1%"}
        self.assertEqual(client.post(root+"catalog-preview", json=source).status_code, 401)
        self.assertEqual(client.post(root+"catalog-preview", json=source, headers={"x-role":"sales"}).status_code, 403)
        parsed = client.post(root+"catalog-preview", json=source, headers={"x-role":"technical"})
        self.assertEqual(parsed.status_code, 200)
        body = {**source, "source_sha256":parsed.json()["source_sha256"], "row_count":1,
                "owner_attestation":"Owner reviewed this excerpt"}
        self.assertEqual(client.post(root+"owner-review-preview", json=body, headers={"x-role":"technical"}).status_code, 403)
        response = client.post(root+"owner-review-preview", json=body, headers={"x-role":"manager"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["cache-control"], "no-store")
        self.assertEqual(response.json()["rows"][0]["review_status"], "OWNER_REVIEWED")
        self.assertEqual(client.post(root+"owner-review-preview", json={**body,"row_count":2},
                                     headers={"x-role":"manager"}).status_code, 422)



class CatalogPersistenceTests(unittest.TestCase):
    def setUp(self):
        import sqlite3
        from research.document_verification.catalog_store import install_catalog_review_schema
        self.db = sqlite3.connect(":memory:", check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("CREATE TABLE users(id INTEGER PRIMARY KEY)")
        self.db.execute("INSERT INTO users VALUES(1)")
        self.db.execute("CREATE TABLE audit_events(action TEXT, data TEXT)")
        install_catalog_review_schema(self.db)
        self.db.commit()
        self.user = {"id":1, "role":"manager"}

    def tearDown(self):
        self.db.close()

    def _review(self):
        from research.document_verification.catalog_parser import parse_catalog
        from research.document_verification.owner_review import record_owner_review
        parsed = parse_catalog(b"1 X TEST Oil Bakery 1%\n")
        return record_owner_review(parsed, expected_sha256=parsed["source_sha256"],
                                   expected_row_count=1, actor_ref="1",
                                   attestation="Owner reviewed this catalog excerpt")

    def _audit(self, db, user, action, entity, entity_id, after=None):
        import json
        db.execute("INSERT INTO audit_events VALUES(?,?)", (action, json.dumps(after)))

    def test_persist_retrieve_and_duplicate_is_idempotent(self):
        from research.document_verification.catalog_store import save_owner_review, list_reviews, get_review
        original = self._review()
        saved, created = save_owner_review(self.db, original, self.user, self._audit)
        self.assertTrue(created)
        self.assertTrue(saved["owner_review"]["recorded_in_erp"])
        self.assertEqual(get_review(self.db, original["source_sha256"]), saved)
        self.assertEqual(len(list_reviews(self.db)),1)
        again, created = save_owner_review(self.db, original, self.user, self._audit)
        self.assertFalse(created)
        self.assertEqual(again, saved)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM audit_events").fetchone()[0],1)
        self.assertFalse(original["owner_review"]["recorded_in_erp"])

    def test_audit_failure_rolls_back_review(self):
        from research.document_verification.catalog_store import save_owner_review, list_reviews
        def bad_audit(*args, **kwargs):
            raise RuntimeError("audit failure")
        with self.assertRaises(RuntimeError):
            save_owner_review(self.db, self._review(), self.user, bad_audit)
        self.assertEqual(list_reviews(self.db), [])

    @unittest.skipUnless(importlib.util.find_spec("fastapi") and importlib.util.find_spec("httpx"),
                         "requires API dependencies")
    def test_persistent_api_role_and_history(self):
        from fastapi import FastAPI, Header, HTTPException
        from fastapi.testclient import TestClient
        from research.document_verification.catalog_api import mount_catalog_review
        app = FastAPI()
        def permit(*roles):
            def check(x_role: str = Header(default="")):
                if not x_role:
                    raise HTTPException(401)
                if x_role not in roles:
                    raise HTTPException(403)
                return {"id":1,"role":x_role}
            return check
        mount_catalog_review(app, permit, lambda: self.db, self._audit)
        client = TestClient(app)
        root = "/v1/research/supplier-documents/"
        source = {"source_text":"1 X TEST Oil Bakery 1%"}
        manager = {"x-role":"manager"}
        preview = client.post(root+"catalog-preview",json=source,headers=manager).json()
        payload = {**source,"source_sha256":preview["source_sha256"],"row_count":1,
                   "owner_attestation":"Owner reviewed this catalog excerpt"}
        self.assertEqual(client.post(root+"owner-review",json=payload,headers={"x-role":"technical"}).status_code,403)
        result = client.post(root+"owner-review",json=payload,headers=manager)
        self.assertEqual(result.status_code,200)
        self.assertTrue(result.json()["created"])
        self.assertEqual(client.get(root+"reviews",headers={"x-role":"sales"}).status_code,403)
        self.assertEqual(client.get(root+"reviews",headers={"x-role":"technical"}).json()[0]["row_count"],1)
        self.assertEqual(client.get(root+"reviews/"+preview["source_sha256"],headers=manager).json()["rows"][0]["review_status"],"OWNER_REVIEWED")



class LockedClaimBenchmarkTests(unittest.TestCase):
    def test_alignment_and_abstention_are_explicit(self):
        from research.document_verification.claim_benchmark import GoldClaim, compare_methods
        gold = [
            GoldClaim("a", "a"*64, "ph_value", "result", "5", "SUPPORTED"),
            GoldClaim("b", "a"*64, "ph_value", "specification", "6", "UNSUPPORTED"),
        ]
        results = compare_methods(gold, {
            "C1": {"a":"SUPPORTED","b":"SUPPORTED"},
            "C2": {"a":"SUPPORTED"},
            "C3": {"a":"ABSTAIN","b":"UNSUPPORTED"},
        })
        self.assertEqual(results["C1"]["false_acceptance_rate"],1)
        self.assertEqual(results["C2"]["missing_predictions"],1)
        self.assertEqual(results["C2"]["abstention_rate"],0.5)
        self.assertEqual(results["C3"]["false_acceptance_rate"],0)
        self.assertEqual(results["C3"]["supported_claim_recall"],0)
        self.assertEqual(results["C3"]["accuracy_including_abstentions"],0.5)

    def test_undefined_far_and_exact_value(self):
        from research.document_verification.claim_benchmark import GoldClaim, evaluate_claims, exact_value
        gold = [GoldClaim("a","a"*64,"unit","result","mg","SUPPORTED")]
        self.assertIsNone(evaluate_claims(gold,{"a":"SUPPORTED"})["false_acceptance_rate"])
        self.assertNotEqual(exact_value("mL"),exact_value("ML"))
        self.assertNotEqual(exact_value("001"),exact_value("1"))

    def test_reject_unresolved_or_unmatched_gold(self):
        from research.document_verification.claim_benchmark import GoldClaim, evaluate_claims
        a = GoldClaim("a","a"*64,"unit","result","mg","SUPPORTED")
        for gold,predictions in (([],{}),([a,a],{}),([a],{"b":"SUPPORTED"}),
            ([GoldClaim("a","a"*64,"unit","result","mg","ABSTAIN")],{})):
            with self.subTest(gold=gold,predictions=predictions), self.assertRaises(ValueError):
                evaluate_claims(gold,predictions)



class HostedPDFPreviewTests(unittest.TestCase):
    @unittest.skipUnless(importlib.util.find_spec("pymupdf") and importlib.util.find_spec("fastapi") and importlib.util.find_spec("httpx"), "requires PDF and API dependencies")
    def test_authorized_pdf_preview_is_advisory_and_bounded(self):
        import pymupdf
        from hashlib import sha256
        from fastapi import FastAPI, Header, HTTPException
        from fastapi.testclient import TestClient
        from research.document_verification.pdf_api import mount_pdf_preview, MAX_BYTES
        app = FastAPI()
        def permit(*roles):
            def check(x_role: str = Header(default="")):
                if not x_role:
                    raise HTTPException(401)
                if x_role not in roles:
                    raise HTTPException(403)
                return {"id":1,"role":x_role}
            return check
        mount_pdf_preview(app, permit)
        doc = pymupdf.open()
        doc.new_page().insert_text((72,72),"TECHNICAL DATA SHEET\nSupplier SKU: CI-001\nPhysical form: Powder")
        raw = doc.tobytes()
        doc.close()
        client = TestClient(app)
        url = "/v1/research/supplier-documents/pdf-preview?filename=fixture.pdf"
        headers={"x-role":"technical","content-type":"application/pdf"}
        self.assertEqual(client.post(url,content=raw).status_code,401)
        self.assertEqual(client.post(url,content=raw,headers={**headers,"x-role":"sales"}).status_code,403)
        self.assertEqual(client.post(url,content=raw,headers={**headers,"content-type":"text/plain"}).status_code,415)
        self.assertEqual(client.post(url,content=b"invalid",headers=headers).status_code,422)
        self.assertEqual(client.post(url,content=b"x"*(MAX_BYTES+1),headers=headers).status_code,413)
        response = client.post(url,content=raw,headers=headers)
        self.assertEqual(response.status_code,200,response.text)
        data=response.json()
        self.assertEqual(data["document_type"],"TDS")
        self.assertEqual(data["source_sha256"],sha256(raw).hexdigest())
        self.assertEqual(data["fields"][0]["page_or_section"],"Page 1")
        self.assertFalse(data["persisted"])
        self.assertFalse(data["technical_approval"])
        self.assertFalse(data["external_llm_used"])
        self.assertEqual(response.headers["cache-control"],"no-store")



class PDFSnapshotTests(unittest.TestCase):
    def setUp(self):
        import sqlite3
        from research.document_verification.pdf_store import install_pdf_review_schema
        self.db=sqlite3.connect(":memory:",check_same_thread=False)
        self.db.row_factory=sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("CREATE TABLE users(id INTEGER PRIMARY KEY)")
        self.db.execute("INSERT INTO users VALUES(1)")
        self.db.execute("CREATE TABLE audit_events(action TEXT)")
        install_pdf_review_schema(self.db)
        self.db.commit()
        self.user={"id":1,"role":"technical"}

    def tearDown(self):
        self.db.close()

    def audit(self,db,user,action,entity,entity_id,after=None):
        db.execute("INSERT INTO audit_events VALUES(?)",(action,))

    def fixture(self):
        return {"source_sha256":"a"*64,"source_file_name":"fixture.pdf",
                "document_type":"TDS","method":"C1_RULE_BASELINE","fields":[],
                "technical_approval":False,"external_llm_used":False,"persisted":False}

    def test_duplicate_snapshot_and_audit_rollback(self):
        from research.document_verification.pdf_store import save_pdf_extraction,list_pdf_extractions
        saved,created=save_pdf_extraction(self.db,self.fixture(),self.user,self.audit)
        self.assertTrue(created)
        self.assertTrue(saved["persisted"])
        self.assertFalse(saved["original_pdf_retained"])
        again,created=save_pdf_extraction(self.db,self.fixture(),self.user,self.audit)
        self.assertFalse(created)
        self.assertEqual(saved,again)
        self.assertEqual(self.db.execute("SELECT count(*) FROM audit_events").fetchone()[0],1)
        def fail(*args,**kwargs):
            raise RuntimeError("audit unavailable")
        with self.assertRaises(RuntimeError):
            save_pdf_extraction(self.db,{**self.fixture(),"source_sha256":"b"*64},self.user,fail)
        self.assertEqual(len(list_pdf_extractions(self.db)),1)

    @unittest.skipUnless(importlib.util.find_spec("pymupdf") and importlib.util.find_spec("fastapi") and importlib.util.find_spec("httpx"),"requires PDF and API dependencies")
    def test_pdf_save_hash_binding_and_history_access(self):
        import pymupdf
        from fastapi import FastAPI, Header, HTTPException
        from fastapi.testclient import TestClient
        from research.document_verification.pdf_api import mount_pdf_preview
        app=FastAPI()
        def permit(*roles):
            def check(x_role: str=Header(default="")):
                if not x_role:
                    raise HTTPException(401)
                if x_role not in roles:
                    raise HTTPException(403)
                return {"id":1,"role":x_role}
            return check
        mount_pdf_preview(app,permit,lambda:self.db,self.audit)
        doc=pymupdf.open()
        doc.new_page().insert_text((72,72),"TECHNICAL DATA SHEET\nSupplier SKU: CI-001\nPhysical form: Powder")
        raw=doc.tobytes()
        doc.close()
        client=TestClient(app)
        root="/v1/research/supplier-documents/"
        headers={"x-role":"technical","content-type":"application/pdf"}
        preview=client.post(root+"pdf-preview",content=raw,headers=headers)
        self.assertEqual(preview.status_code,200)
        source=preview.json()["source_sha256"]
        bad=client.post(root+"pdf-save?source_hash="+"b"*64,content=raw,headers=headers)
        self.assertEqual(bad.status_code,409)
        save=client.post(root+"pdf-save?source_hash="+source,content=raw,headers=headers)
        self.assertEqual(save.status_code,200,save.text)
        self.assertTrue(save.json()["created"])
        self.assertEqual(client.get(root+"pdf-history").status_code,401)
        self.assertEqual(client.get(root+"pdf-history",headers={"x-role":"sales"}).status_code,403)
        self.assertEqual(len(client.get(root+"pdf-history",headers=headers).json()),1)
        detail=client.get(root+"pdf-history/"+source,headers=headers).json()
        self.assertTrue(detail["persisted"])
        self.assertFalse(detail["technical_approval"])
        self.assertEqual(client.post(root+"pdf-save?source_hash="+source,content=raw,headers=headers).json()["created"],False)



class CatalogLinkValidationTests(unittest.TestCase):
    def test_exact_code_does_not_establish_supplier_identity(self):
        from datetime import date
        from research.document_verification.catalog_link_validation import assess_catalog_link
        snapshot={"persisted":True,"source_sha256":"a"*64,"document_type":"TDS",
                  "metadata":[{"metadata_field":"supplier_sku_candidate","raw_value":"001","verbatim_value":"Supplier SKU: 001","page_or_section":"Page 1"}],
                  "fields":[{"field_supported":"physical_form","raw_value":"Powder","verbatim_value":"Physical form: Powder","page_or_section":"Page 1"}]}
        catalog={"source_sha256":"b"*64,"owner_review":{"recorded_in_erp":True},
                 "rows":[{"product_code":"001","product_name":"Fixture","review_status":"OWNER_REVIEWED"}]}
        result=assess_catalog_link(snapshot,catalog,"001",date(2026,12,8))
        self.assertEqual(result["identity_check"],"CODE_MATCH_ONLY")
        self.assertFalse(result["supplier_identity_verified"])
        self.assertFalse(result["technical_approval"])
        self.assertEqual(result["findings"][0]["finding"],"NEEDS_HUMAN_REVIEW")
        snapshot["metadata"][0]["raw_value"]="1"
        self.assertEqual(assess_catalog_link(snapshot,catalog,"001",date(2026,12,8))["identity_check"],"CODE_MISMATCH")
        with self.assertRaises(ValueError):
            assess_catalog_link(snapshot,catalog,"unknown",date(2026,12,8))

    def test_ambiguous_code_never_passes(self):
        from datetime import date
        from research.document_verification.catalog_link_validation import assess_catalog_link
        snapshot={"persisted":True,"source_sha256":"a"*64,"document_type":"SDS","fields":[],
                  "metadata":[{"metadata_field":"supplier_sku_candidate","raw_value":v,"verbatim_value":"Supplier SKU: "+v,"page_or_section":"Page 1"} for v in ("A","B")]}
        catalog={"source_sha256":"b"*64,"owner_review":{"recorded_in_erp":True},
                 "rows":[{"product_code":"A","product_name":"Fixture","review_status":"OWNER_REVIEWED"}]}
        result=assess_catalog_link(snapshot,catalog,"A",date(2026,12,8))
        self.assertEqual(result["identity_check"],"AMBIGUOUS_CODE")
        self.assertFalse(result["research_result"])



class ResearchReadinessTests(unittest.TestCase):
    def test_inventory_never_implies_benchmark_results(self):
        import sqlite3
        from research.document_verification.research_readiness import summarize_readiness
        with sqlite3.connect(":memory:") as db:
            db.row_factory=sqlite3.Row
            db.execute("CREATE TABLE research_catalog_reviews(row_count INTEGER)")
            db.execute("CREATE TABLE research_pdf_extractions(document_type TEXT)")
            db.execute("INSERT INTO research_catalog_reviews VALUES(151)")
            db.executemany("INSERT INTO research_pdf_extractions VALUES(?)",[("SDS",),("COA",),("SDS",)])
            result=summarize_readiness(db)
            self.assertEqual(result["catalog_rows_across_snapshots"],151)
            self.assertEqual(result["pdf_snapshots"],3)
            self.assertEqual(result["pdf_snapshots_by_type"],{"SDS":2,"COA":1})
            self.assertIsNone(result["metrics"])
            self.assertIsNone(result["independently_adjudicated_gold_claims"])
            self.assertFalse(result["benchmark_ready"])

    def test_workspace_unique_ids_and_single_c3_handler(self):
        import re
        from html.parser import HTMLParser
        from research.document_verification.catalog_ui import workspace_html
        class IDs(HTMLParser):
            def __init__(self):
                super().__init__()
                self.ids=[]
            def handle_starttag(self,tag,attrs):
                self.ids.extend(v for k,v in attrs if k=="id")
        html=workspace_html()
        parser=IDs()
        parser.feed(html)
        self.assertEqual(len(parser.ids),len(set(parser.ids)))
        self.assertEqual(html.count('$("linkRun").onclick='),1)
        self.assertNotIn("syncLink()",html)
        self.assertNotIn("currentPDF",html)
        script=html.split("<script>",1)[1].split("</script>",1)[0]
        self.assertTrue(set(re.findall(r'\$\("([^"]+)"\)',script)).issubset(set(parser.ids)))


class PairedExperimentTests(unittest.TestCase):
    def test_single_llm_call_and_paired_c3_input(self):
        from datetime import date
        from research.document_verification.pdf_ingestion import PDFExtractionResult, PDFPageText
        from research.document_verification.paired_experiment import paired_extraction, fingerprint
        text="TECHNICAL DATA SHEET\nSupplier SKU: 001\nPhysical form: Powder"
        pdf=PDFExtractionResult("fixture.pdf","a"*64,1,(PDFPageText(1,text,"PDF_TEXT",len(text)),),())
        class Provider:
            model_version="software-fixture-not-real-model"
            calls=0
            def complete_json(self,**kwargs):
                self.calls+=1
                return {"document_type":"TDS","document_metadata":{
                    "supplier_sku_candidate":{"raw_value":"001","verbatim_value":"Supplier SKU: 001","page_number":1}},
                    "fields":[{"field_supported":"physical_form","raw_value":"Powder",
                               "verbatim_value":"Physical form: Powder","page_number":1,"context":"DOCUMENT_STATEMENT"}]}
        provider=Provider()
        args=dict(provider=provider,run_id="fixture",dataset_version="fixture",
                  code_commit="b"*40,split="exploratory",as_of_date=date(2026,12,11),
                  expected_supplier_sku="001",supplier_mapping_ref="fixture-mapping")
        run=paired_extraction(pdf,**args)
        self.assertEqual(provider.calls,1)
        self.assertEqual(run["C3"]["input_c2_sha256"],fingerprint(run["C2"]))
        self.assertEqual(run["C3"]["findings"][0]["finding"],"SUPPORTED_CANDIDATE")
        self.assertEqual(run["C2"]["fields"][0]["raw_value"],"Powder")
        self.assertFalse(run["technical_approval"])
        self.assertIsNone(run["metrics"])
        self.assertEqual(run["timing_ms"]["C3_total_excluding_preprocessing"],
                         run["timing_ms"]["C2_extraction"]+run["timing_ms"]["C3_incremental_validation"])
        with self.assertRaises(ValueError):
            paired_extraction(pdf,**{**args,"supplier_mapping_ref":None})
        self.assertEqual(provider.calls,1)
        no_mapping=paired_extraction(pdf,**{**args,"expected_supplier_sku":None,"supplier_mapping_ref":None})
        self.assertEqual(no_mapping["C3"]["findings"][0]["finding"],"NEEDS_HUMAN_REVIEW")

    def test_unreadable_pages_prevent_partial_benchmark(self):
        from datetime import date
        from research.document_verification.pdf_ingestion import PDFExtractionResult, PDFPageText
        from research.document_verification.paired_experiment import paired_extraction
        class NeverCalled:
            model_version="fixture"
            def complete_json(self,**kwargs):
                raise AssertionError("Incomplete PDF must not be sent to provider")
        pdf=PDFExtractionResult("fixture.pdf","a"*64,1,(PDFPageText(1,"","OCR_UNAVAILABLE",0,"Unreadable"),),("Unreadable",))
        with self.assertRaisesRegex(ValueError,"Incomplete preprocessing"):
            paired_extraction(pdf,provider=NeverCalled(),run_id="fixture",dataset_version="fixture",
                              code_commit="b"*40,split="locked_test",as_of_date=date(2026,12,11),
                              expected_supplier_sku=None,supplier_mapping_ref=None)

if __name__ == "__main__":
    unittest.main()
