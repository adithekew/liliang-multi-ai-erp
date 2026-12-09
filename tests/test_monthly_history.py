"""Tests of metadata-only history; artificial fixtures are software tests only."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi import FastAPI, Header, HTTPException
from fastapi.testclient import TestClient
from research.monthly_api import mount_monthly_api
from research.monthly_history import install_history_schema, provenance

def permit(*roles):
    def check(x_test_role:str=Header(default="")):
        if not x_test_role:
            raise HTTPException(401)
        if x_test_role not in roles:
            raise HTTPException(403)
        return {"role":x_test_role,"id":1}
    return check

class MonthlyHistoryTests(unittest.TestCase):
    def test_fingerprints_and_opt_in_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"history.db"
            def connect():
                db=sqlite3.connect(path,check_same_thread=False)
                db.row_factory=sqlite3.Row
                return db
            db=connect()
            with db: install_history_schema(db)
            db.close()
            app=FastAPI()
            mount_monthly_api(app,permit,connect)
            c=TestClient(app)
            h={"X-Test-Role":"admin"}
            body={"confirmation":"AUTHORIZED COMPANY ATTESTED MONTHLY PILOT",
                  "cohort_frozen_before_evaluation":True,
                  "rows":[{"sku":"TEST-SECRET","month":f"2020-{m:02d}",
                           "qty_kg":10,"month_complete":True} for m in range(1,13)]}
            p="/v1/research/monthly/backtest"
            with patch.dict("os.environ",{"MONTHLY_HISTORY_ENABLED":"0"}):
                a=c.post(p,json=body,headers=h)
                self.assertEqual(a.status_code,200,a.text)
                self.assertFalse(a.json()["aggregate_history_saved"])
                self.assertEqual(c.get("/v1/research/monthly/history",headers=h).status_code,409)
                body.update(save_aggregate_history=True,source_ref="DOC-TEST-001")
                self.assertEqual(c.post(p,json=body,headers=h).status_code,409)
            with patch.dict("os.environ",{"MONTHLY_HISTORY_ENABLED":"1"}):
                self.assertEqual(c.post(p,json=body,headers={"X-Test-Role":"technical"}).status_code,403)
                b=c.post(p,json=body,headers=h)
                self.assertEqual(b.status_code,200,b.text)
                self.assertTrue(b.json()["aggregate_history_saved"])
                self.assertFalse(b.json()["persisted"])
                self.assertEqual(a.json()["provenance"]["dataset_sha256"],b.json()["provenance"]["dataset_sha256"])
                self.assertEqual(a.json()["provenance"]["result_sha256"],b.json()["provenance"]["result_sha256"])
                self.assertEqual(c.get("/v1/research/monthly/history",headers={"X-Test-Role":"sales"}).status_code,403)
                history=c.get("/v1/research/monthly/history",headers=h)
                self.assertEqual(history.status_code,200,history.text)
                self.assertEqual(len(history.json()["rows"]),1)
                self.assertNotIn("TEST-SECRET",history.text)
                self.assertNotIn('"predictions"',history.text)
                self.assertFalse(history.json()["raw_data_stored"])
                body["rows"].reverse()
                body["save_aggregate_history"]=False
                r=c.post(p,json=body,headers=h)
                self.assertEqual(r.status_code,200,r.text)
                self.assertEqual(b.json()["provenance"]["dataset_sha256"],r.json()["provenance"]["dataset_sha256"])
                self.assertEqual(b.json()["provenance"]["result_sha256"],r.json()["provenance"]["result_sha256"])
                body["rows"][0]["qty_kg"]=20
                r=c.post(p,json=body,headers=h)
                self.assertNotEqual(b.json()["provenance"]["dataset_sha256"],r.json()["provenance"]["dataset_sha256"])
