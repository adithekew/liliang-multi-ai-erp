import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
import research_staging


class ResearchStagingSetupTests(unittest.TestCase):
    def test_missing_credentials_exposes_only_setup(self):
        with patch.dict("os.environ", {}, clear=True):
            client = TestClient(research_staging.build_app())
            self.assertEqual(client.get("/healthz").json()["ready"], False)
            self.assertEqual(client.get("/readyz").status_code,503)
            self.assertEqual(client.get("/research/supplier-documents").status_code,503)
            self.assertEqual(client.get("/v1/research/supplier-documents/reviews").status_code,404)
            self.assertEqual(client.post("/v1/auth/login",json={}).status_code,404)

    def test_reject_unrelated_database(self):
        env={"APP_ENV":"research-staging","ENABLE_SUPPLIER_DOCUMENT_RESEARCH":"true",
             "DATABASE_URL":"postgresql://localhost/erp_main","ADMIN_EMAIL":"ci@example.test",
             "ADMIN_PASSWORD":"fixture-only-123456","SECRET_KEY":"fixture-only-"*4}
        self.assertFalse(research_staging.configured(env))
        env["DATABASE_URL"]="postgresql://localhost/liliang_supplier_research"
        self.assertTrue(research_staging.configured(env))

if __name__=="__main__":
    unittest.main()
