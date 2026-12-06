import unittest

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

    def test_wrong_value_counts_as_false_positive_and_false_negative(self):
        result = evaluate_field_extraction(
            [{"ph_value": "5.2", "density_value": "1.2 g/mL"}],
            [{"ph_value": "5.5"}],
        )
        self.assertEqual(result["true_positive"], 0)
        self.assertEqual(result["false_positive"], 2)
        self.assertEqual(result["false_negative"], 1)
        self.assertEqual(result["document_exact_match_accuracy"], 0.0)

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


if __name__ == "__main__":
    unittest.main()
