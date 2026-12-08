"""Exercise actual ERP auth, PostgreSQL persistence and audit on isolated CI database."""
import unittest
from fastapi.testclient import TestClient
from app import app, connect, ADMIN_EMAIL, ADMIN_PASSWORD


class PostgresResearchIntegration(unittest.TestCase):
    def test_authenticated_catalog_review_and_atomic_audit(self):
        root = "/v1/research/supplier-documents/"
        with TestClient(app) as client:
            auth = client.post("/v1/auth/login",json={"email":ADMIN_EMAIL,"password":ADMIN_PASSWORD})
            self.assertEqual(auth.status_code,200)
            headers={"Authorization":"Bearer "+auth.json()["access_token"]}
            self.assertEqual(client.get("/research/supplier-documents").status_code,200)
            self.assertEqual(client.get(root+"reviews").status_code,401)
            src={"source_text":"1 CI-RESEARCH-ONLY TEST Oil Bakery 1%"}
            preview=client.post(root+"catalog-preview",json=src,headers=headers)
            self.assertEqual(preview.status_code,200)
            source=preview.json()["source_sha256"]
            payload={**src,"source_sha256":source,"row_count":1,
                     "owner_attestation":"Owner statement for CI test fixture only"}
            with connect() as db:
                original=db.execute("SELECT COUNT(*) AS n FROM products").fetchone()["n"]
                db.execute("DELETE FROM research_catalog_reviews WHERE source_sha256=?",(source,))
            first=client.post(root+"owner-review",json=payload,headers=headers)
            self.assertEqual(first.status_code,200,first.text)
            self.assertTrue(first.json()["created"])
            again=client.post(root+"owner-review",json=payload,headers=headers)
            self.assertEqual(again.status_code,200)
            self.assertFalse(again.json()["created"])
            detail=client.get(root+"reviews/"+source,headers=headers)
            self.assertEqual(detail.status_code,200)
            self.assertTrue(detail.json()["owner_review"]["recorded_in_erp"])
            with connect() as db:
                self.assertEqual(db.execute("SELECT COUNT(*) AS n FROM products").fetchone()["n"],original)
                events=db.execute("SELECT after_json FROM transaction_events WHERE action='RESEARCH_CATALOG_OWNER_REVIEW'").fetchall()
                self.assertTrue(any(source in (e["after_json"] or "") for e in events))

    def test_pdf_snapshot_with_real_postgres(self):
        import pymupdf
        from hashlib import sha256
        doc=pymupdf.open()
        doc.new_page().insert_text((72,72),"TECHNICAL DATA SHEET\nSupplier SKU: CI-PDF\nPhysical form: Powder")
        raw=doc.tobytes()
        doc.close()
        source=sha256(raw).hexdigest()
        root="/v1/research/supplier-documents/"
        with TestClient(app) as client:
            auth=client.post("/v1/auth/login",json={"email":ADMIN_EMAIL,"password":ADMIN_PASSWORD})
            self.assertEqual(auth.status_code,200)
            headers={"Authorization":"Bearer "+auth.json()["access_token"],"Content-Type":"application/pdf"}
            with connect() as db:
                baseline=db.execute("SELECT COUNT(*) AS n FROM research_catalog_reviews").fetchone()["n"]
                db.execute("DELETE FROM research_pdf_extractions WHERE source_sha256=?",(source,))
            preview=client.post(root+"pdf-preview",content=raw,headers=headers)
            self.assertEqual(preview.status_code,200,preview.text)
            save=client.post(root+"pdf-save?source_hash="+source,content=raw,headers=headers)
            self.assertEqual(save.status_code,200,save.text)
            self.assertTrue(save.json()["created"])
            self.assertFalse(client.post(root+"pdf-save?source_hash="+source,content=raw,headers=headers).json()["created"])
            detail=client.get(root+"pdf-history/"+source,headers=headers)
            self.assertEqual(detail.status_code,200)
            self.assertFalse(detail.json()["original_pdf_retained"])
            self.assertFalse(detail.json()["technical_approval"])
            with connect() as db:
                self.assertEqual(db.execute("SELECT COUNT(*) AS n FROM research_catalog_reviews").fetchone()["n"],baseline)
                events=db.execute("SELECT after_json FROM transaction_events WHERE action='RESEARCH_PDF_EXTRACTION_SAVED'").fetchall()
                self.assertTrue(any(source in (e["after_json"] or "") for e in events))

if __name__=="__main__":
    unittest.main()
